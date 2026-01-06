from stats import crea_report_semplice
from data_manager import (
    lista_anni_disponibili,
    carica_players_atp_df,
    carica_matches_atp_df,
)
# Funzione che permette all'utente di scegliere gli anni
def scegli_intervallo_anni(anni_disponibili):
    print("\n=== Scelta anni ===")

    # Mostro all'utente l'intervallo disponibile
    min_anno = min(anni_disponibili)
    max_anno = max(anni_disponibili)
    print(f"Nel dataset ci sono match dal {min_anno} al {max_anno}.")

    while True:
        start_str = input("Inserisci anno iniziale: ")
        end_str = input("Inserisci anno finale: ")

        # Controllo che siano numeri
        if not start_str.isdigit() or not end_str.isdigit():
            print("Errore: devi inserire solo numeri (es. 2022). Riprova.")
            continue

        start = int(start_str)
        end = int(end_str)

        # Se l'utente inserisce al contrario, li scambio
        if end < start:
            start, end = end, start

        # Controllo che l'intervallo sia dentro ai dati disponibili
        if start < min_anno or end > max_anno:
            print("Errore: l'intervallo scelto non è disponibile nel dataset. Riprova.")
            continue

        # Costruisco la lista degli anni dall'anno inserito come start all'anno inserito come end, andando avanti di 1
        anni_scelti = list(range(start, end + 1))
        return anni_scelti

# Funzione che chiede un nome/cognome
def cerca_e_seleziona_giocatore(players_df):
    print("\n=== Ricerca giocatore ===")
    # input legge la stringa, strip toglie spazzi all'inizio e alla fine e lower rende tutto minuscolo
    query = input("Scrivi nome o cognome: ").strip().lower()

    # Se l'utente non scrive nulla, annullo
    if query == "":
        print("Ricerca vuota. Operazione annullata.")
        return None

    # Prepara due colonne testuali
    first = players_df["first_name"].str.lower()
    last = players_df["last_name"].str.lower()

    # Creo una maschera booleana: True dove query è contenuta nel nome o nel cognome
    mask = first.str.contains(query) | last.str.contains(query)

    risultati = players_df[mask].copy()

    if risultati.empty:
        print("Nessun giocatore trovato.")
        return None

    # Creo una colonna "full_name" per stampare bene nome+cognome
    risultati["full_name"] = risultati["first_name"] + " " + risultati["last_name"]
    risultati = risultati.head(20)  # limito a 20 risultati per non stampare troppo

    print("\nRisultati (massimo 20):")
    
    for index, row in risultati.iterrows():
        player_id = row["player_id"]
        full_name = row["full_name"].strip()
        print(index,player_id, full_name)

    while True:
        scelta_str = input("\nScegli un numero della lista (0 per annullare): ")

        if not scelta_str.isdigit():
            print("Errore: inserisci un numero.")
            continue

        scelta = int(scelta_str)

        if scelta == 0:
            print("Selezione annullata.")
            return None

        if scelta < 1 or scelta > len(risultati):
            print("Errore: numero fuori range. Riprova.")
            continue

        # Prendo la riga scelta (indice: scelta-1 perché la lista parte da 1)
        selezionato = risultati.iloc[scelta - 1]
        return int(selezionato["player_id"])

def filtra_partite_giocatore(matches_df, player_id):
    mask = (matches_df["winner_id"] == player_id) | (matches_df["loser_id"] == player_id)
    return matches_df[mask].copy()


def main():
    print("=== Tennis Analyzer (dataset locale da tennis_atp) ===")

    # 1) Leggo gli anni disponibili dal dataset
    anni_disp = lista_anni_disponibili()
    if len(anni_disp) == 0:
        print("Non ho trovato file atp_matches_YYYY.csv nella cartella dataset.")
        return

    # 2) L'utente sceglie l'intervallo di anni da caricare
    anni_scelti = scegli_intervallo_anni(anni_disp)
    print(f"\nAnni scelti: {anni_scelti[0]} - {anni_scelti[-1]}")

    # 3) Carico i giocatori (players) e i match degli anni scelti
    print("\nCaricamento giocatori...")
    players_df = carica_players_atp_df()

    print("Caricamento partite (match)...")
    matches_df = carica_matches_atp_df(anni_scelti)

    # 4) Ricerca e selezione giocatore
    player_id = cerca_e_seleziona_giocatore(players_df)
    if player_id is None:
        return

    # 5) Filtro le partite del giocatore
    partite_giocatore_df = filtra_partite_giocatore(matches_df, player_id)

    print("\n=== RISULTATO ===")
    print(f"Player ID selezionato: {player_id}")
    print(f"Numero partite trovate: {len(partite_giocatore_df)}")

    # Stampo preview (prime 5)
    if len(partite_giocatore_df) > 0:
        print("\nPrime 5 partite (preview):")
        print(partite_giocatore_df.head(5)[["tourney_name", "surface", "tourney_date", "winner_id", "loser_id"]])

    # 6) Creo report statistiche (DEVE stare dentro main!)
    report = crea_report_semplice(partite_giocatore_df, player_id)

    print("\n=== REPORT ===")
    print(f"Partite: {report['matches']}")
    print(f"Vittorie: {report['wins']}")
    print(f"Sconfitte: {report['losses']}")
    print(f"Win rate: {report['winrate_pct']:.2f}%")

    print("\nWin rate per superficie:")
    for surf, wr in report["winrate_superficie"].items():
        print(f"  {surf}: {wr:.2f}%")

    print("\nStatistiche servizio (medie):")
    for k, v in report["stats_servizio"].items():
        if v is None:
            print(f"  {k}: dato non disponibile")
        else:
            print(f"  {k}: {v:.2f}")

    print("\nConsigli:")
    for c in report["consigli"]:
        print(f"- {c}")

if __name__ == "__main__":
    main()





