import json
import os
from typing import TypedDict

from google import genai
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

# Répertoire clients GIGC BTP (format international sans "+")
CLIENTS_GIGC = {
    "kossi": {"nom": "M. Kossi", "tel": "22890000001"},
    "amadou": {"nom": "M. Amadou", "tel": "22890000002"},
    # Ajoute ici les vrais numéros de tes clients GIGC BTP
}


class RelaisState(TypedDict):
    ordre_dg: str
    client_nom: str
    client_tel: str
    message_client: str
    statut: str


_pool = None
_graph = None
_send_whatsapp_fn = None


def _extraire_ordre(texte: str) -> dict:
    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = (
        "Tu es Samira, assistante de direction chez GIGC BTP SARL U. "
        "Extrait le destinataire et le message professionnel poli à envoyer au client "
        "à partir de cet ordre du Directeur. Réponds UNIQUEMENT en JSON strict : "
        '{"cle_client": "prenom ou nom en minuscules", "message": "texte pret a envoyer au client"}.\n\n'
        f"Ordre du DG : {texte}"
    )
    for model_name in ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite"):
        try:
            resp = client.models.generate_content(model=model_name, contents=prompt)
            raw = resp.text.strip().removeprefix("```json").removesuffix("```").strip()
            return json.loads(raw)
        except Exception as exc:
            print(f"[RelaisDG] Erreur modele {model_name}: {exc}", flush=True)
    raise RuntimeError("Impossible d'extraire l'ordre du DG via Gemini.")


def noeud_preparer_relais(state: RelaisState) -> dict:
    info = _extraire_ordre(state["ordre_dg"])
    cle = info.get("cle_client", "").lower().strip()
    fiche = CLIENTS_GIGC.get(cle)
    if not fiche:
        return {
            "client_nom": cle or "Inconnu",
            "client_tel": "",
            "message_client": info.get("message", ""),
            "statut": "CLIENT_INTROUVABLE",
        }
    return {
        "client_nom": fiche["nom"],
        "client_tel": fiche["tel"],
        "message_client": info.get("message", ""),
        "statut": "PRET_POUR_VALIDATION",
    }


def noeud_valider_et_envoyer(state: RelaisState) -> dict:
    if state["statut"] == "CLIENT_INTROUVABLE":
        return {"statut": "ANNULE_CLIENT_INCONNU"}

    # Pause durable dans PostgreSQL : tout envoi réel reste APRES interrupt()
    decision = interrupt({
        "client_nom": state["client_nom"],
        "client_tel": state["client_tel"],
        "message_client": state["message_client"],
    })

    if str(decision).strip().lower() in ("oui", "ok", "valider", "yes", "go"):
        if _send_whatsapp_fn:
            _send_whatsapp_fn(state["client_tel"], state["message_client"])
        return {"statut": "ENVOYE"}

    return {"statut": "ANNULE_PAR_DG"}


def init_relais_graph(send_whatsapp_callback):
    global _pool, _graph, _send_whatsapp_fn
    _send_whatsapp_fn = send_whatsapp_callback
    if not DATABASE_URL:
        print("[RelaisDG] DATABASE_URL manquante : relais desactive.", flush=True)
        return None

    _pool = ConnectionPool(
        conninfo=DATABASE_URL,
        max_size=10,
        kwargs={"autocommit": True, "row_factory": dict_row},
    )
    checkpointer = PostgresSaver(_pool)
    checkpointer.setup()

    builder = StateGraph(RelaisState)
    builder.add_node("preparer", noeud_preparer_relais)
    builder.add_node("valider_et_envoyer", noeud_valider_et_envoyer)
    builder.add_edge(START, "preparer")
    builder.add_edge("preparer", "valider_et_envoyer")
    builder.add_edge("valider_et_envoyer", END)

    _graph = builder.compile(checkpointer=checkpointer)
    print("[RelaisDG] Graphe LangGraph pret sur PostgreSQL.", flush=True)
    return _graph


def traiter_message_directeur(dg_phone: str, texte: str) -> str:
    if _graph is None:
        return "Le module Relais DG (DATABASE_URL) n'est pas encore initialise."

    config = {"configurable": {"thread_id": f"gigc:relais_dg:{dg_phone}"}}
    snapshot = _graph.get_state(config)

    if snapshot and snapshot.next:
        res = _graph.invoke(Command(resume=texte), config=config)
        if res.get("statut") == "ENVOYE":
            return f"Reçu Patron ! Message envoyé à {res['client_nom']} (+{res['client_tel']})."
        return "Envoi annulé comme demandé."

    res = _graph.invoke(
        {"ordre_dg": texte, "client_nom": "", "client_tel": "", "message_client": "", "statut": ""},
        config=config,
    )
    if "__interrupt__" in res:
        payload = res["__interrupt__"][0].value
        return (
            f"Confirmation avant envoi :\n"
            f"- Destinataire : {payload['client_nom']} (+{payload['client_tel']})\n"
            f"- Message : « {payload['message_client']} »\n\n"
            f"Répondez OUI pour envoyer ou NON pour annuler."
        )
    if res.get("statut") == "ANNULE_CLIENT_INCONNU":
        return f"Client « {res.get('client_nom')} » introuvable dans CLIENTS_GIGC."
    return "Reçu Patron."
