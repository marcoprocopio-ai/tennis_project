# In questo Modulo aggiungiamo le funzioni che ci permetteranno di: calcolare statistiche, filtrare partite e generare consigli per il giocatore
import pandas as pd

# Funzione che aggiunge una colonna dove true se il giocatore ha vinto
def aggiungi_colonna_is_win(df, player_id):
    df = df.copy()
    df["is_win"] = df["winner_id"] == player_id
    return df

# Funzione che ritorna partite totali, vittorie, sconfitte e win rate
def riepilogo_generale(df):
    total = len(df)
    wins = int(df["is_win"].sum())
    losses = total - wins
    winrate = (wins / total * 100) if total > 0 else 0.0

    return total, wins, losses, winrate


# Funzione che calcola win rate su superficie
def winrate_per_superficie(df):
    if "surface" not in df.columns or len(df) == 0:
        return {}

    # media di True/False per ogni superficie
    per_surface = df.groupby("surface")["is_win"].mean() * 100
    return per_surface.to_dict()


# Funzione che calcola alcune statistiche di servizio.
def statistiche_servizio_base(df, player_id):
  
    # Se le colonne non esistono, restituiamo None
    colonne_necessarie = ["w_ace", "l_ace", "w_df", "l_df", "w_1stIn", "l_1stIn", "w_svpt", "l_svpt"]
    for c in colonne_necessarie:
        if c not in df.columns:
            return {
                "ace_medi": None,
                "doppi_falli_medi": None,
                "prime_in_pct_media": None
            }

    # Separo partite vinte e perse dal giocatore
    vinte = df[df["winner_id"] == player_id].copy()
    perse = df[df["loser_id"] == player_id].copy()

    # Converto in numerico (se ci sono stringhe strane diventano NaN)
    vinte["w_ace"] = pd.to_numeric(vinte["w_ace"], errors="coerce")
    vinte["w_df"] = pd.to_numeric(vinte["w_df"], errors="coerce")
    vinte["w_1stIn"] = pd.to_numeric(vinte["w_1stIn"], errors="coerce")
    vinte["w_svpt"] = pd.to_numeric(vinte["w_svpt"], errors="coerce")

    perse["l_ace"] = pd.to_numeric(perse["l_ace"], errors="coerce")
    perse["l_df"] = pd.to_numeric(perse["l_df"], errors="coerce")
    perse["l_1stIn"] = pd.to_numeric(perse["l_1stIn"], errors="coerce")
    perse["l_svpt"] = pd.to_numeric(perse["l_svpt"], errors="coerce")

    # Ace e doppi falli del giocatore:
    # - nelle vittorie: stanno nelle colonne w_...
    # - nelle sconfitte: stanno nelle colonne l_...
    ace_all = pd.concat([vinte["w_ace"], perse["l_ace"]], ignore_index=True)
    df_all = pd.concat([vinte["w_df"], perse["l_df"]], ignore_index=True)

    # Prime in % del giocatore:
    # - nelle vittorie: w_1stIn / w_svpt
    # - nelle sconfitte: l_1stIn / l_svpt
    prime_in_vinte = (vinte["w_1stIn"] / vinte["w_svpt"]) * 100
    prime_in_perse = (perse["l_1stIn"] / perse["l_svpt"]) * 100
    prime_in_all = pd.concat([prime_in_vinte, prime_in_perse], ignore_index=True)

    return {
        "ace_medi": ace_all.mean(),
        "doppi_falli_medi": df_all.mean(),
        "prime_in_pct_media": prime_in_all.mean()
    }

def consigli_base(winrate, stats_servizio):

    consigli = []

    ace = stats_servizio.get("ace_medi")
    doppi_falli = stats_servizio.get("doppi_falli_medi")
    prime_in = stats_servizio.get("prime_in_pct_media")

    df_bassi = (doppi_falli is not None and doppi_falli < 2)
    df_ok = (doppi_falli is not None and 2 <= doppi_falli <= 3)
    df_alti = (doppi_falli is not None and doppi_falli > 3)

    prime_basse = (prime_in is not None and prime_in < 45)
    prime_ok = (prime_in is not None and 45 <= prime_in <= 65)
    prime_alte = (prime_in is not None and prime_in > 65)

    ace_bassi = (ace is not None and ace < 3)
    ace_ok = (ace is not None and 3 <= ace <= 5)
    ace_alti = (ace is not None and ace > 5)

    # Per evitare duplicati
    def add(msg: str):
        if msg and msg not in consigli:
            consigli.append(msg)

    # Gestione winrate mancante
    if winrate is None:
        add("Win rate non disponibile: impossibile dare consigli contestuali sul livello.")
    else:
        if winrate < 25:
            if df_alti and prime_basse:
                add("Win rate < 25% con prime basse e doppi falli alti: Priorità assoluta migliorare la stabilità del servizio con una prima e seconda più sicure.")
            elif df_alti and (prime_ok or prime_alte or prime_in is None):
                add("Win rate < 25% con doppi falli alti: Buona prima palla ma la seconda regala punti mettendo in difficoltà il giocatore e portandolo a perdere il match.")
            elif (df_ok or df_bassi or doppi_falli is None) and prime_basse:
                add("Win rate < 25% con prime basse: Servizio sicuro ma non determinante ai fini del match, migliorare la prima di servizio e costanza in game.")
            elif df_bassi and (prime_ok or prime_alte):
                add("Win rate < 25% con doppi falli bassi e prime buone: il servizio è il punto di forza ma ciò non basta ad assicurarsi il match, è necessario migliorare il focus sugli scambi evitando errori non forzati.")
            elif ace_alti:
                add("Win rate < 25% ma ace alti: il servizio produce molti punti gratis, perdendo però troppi scambi in risposta. Serve un focus sulla costanza in game.")
            elif ace_bassi and (prime_ok or prime_alte) and (df_ok or df_bassi):
                add("Win rate < 25% con servizio bilanciato: Pochi ace compensati da una buona costanza con il servizio specialmente con una buona media di prime dentro, che consentono il giocatore di focalizzare il match sulle risposte.")
            else:
                add("Win rate < 25%: Win rate basso con statistiche di servizio nella media, serve più costanza in game ed un miglioramento generale sulle abilità di base.")

        elif 25 <= winrate < 40:
            if df_alti and prime_basse:
                add("Win rate 25-40%: Servizio instabile con bassa media di prime in campo, serve il servizio ed il focus in risposta.")
            elif df_alti:
                add("Win rate 25-40%: Win rate non sufficiente giustificato da doppi falli alti che regalano punti agli avversari portando ad un crollo drastico delle performance.")
            elif prime_basse and (df_ok or df_bassi or doppi_falli is None):
                add("Win rate 25-40% con prime basse: Win rate non sufficiente con un servizio non determinante nonostante una moderata media di doppi falli che non porta punti gratis all'avversario.")
            elif prime_alte and (df_ok or df_bassi) and (ace_bassi or ace_ok):
                add("Win rate 25-40%: Win rate non sufficiente ma con ottima media di prime a segno e buon servizio nel complesso, che con un focus particolare sulla costanza in game potrebbe portare ad un miglioramento sostanziale.")
            elif ace_bassi and prime_ok and (df_ok or df_bassi):
                add("Win rate 25-40%: Win rate non sufficiente con servizio stabile ma poco incisivo che non aiuta il giocatore ad avere la meglio in campo.")
            else:
                add("Win rate 25-40%: Win rate non sufficiente, con statistiche nella media, serve più costanza in game ed un miglioramento mirato sulle abilità di base.")

        elif 40 <= winrate < 50:
            if df_alti:
                add("Win rate 40-50%: Win rate quasi sufficiente, ma limitato gravemente da una media troppo elevata di doppi falli, che regala punti gratis all'avversario")
            elif prime_basse:
                add("Win rate 40-50%: Win rate quasi sufficiente, ma limitato gravemente da una media troppo elevata di poche prime in campo, che porta il giocatore a doversi difendere dalle risposte dell'avversario.")
            elif prime_alte and (df_ok or df_bassi) and ace_bassi:
                add("Win rate 40-50%: Win rate quasi sufficiente ma con un ottima media di prime in campo che non viene alterata dai doppi falli e da gli ace che si equivalgono.")
            elif ace_alti and (df_ok or df_bassi):
                add("Win rate 40-50%: Win rate quasi sufficiente dove il punto forte è il servizio determinata da un'alta media di ace e buona preparazione fisica.")
            elif ace_alti and df_alti:
                add("Win rate 40-50%: Win rate quasi sufficiente con un servizio efficace determinato da un'alta media di ace ma limitata da un'alta media di doppi falli.")
            else:
                add("Win rate 40-50%: Win rate quasi sufficiente, con statistiche nella media, serve più costanza in game ed un miglioramento mirato sulle abilità di base.")

        elif 50 <= winrate < 60:
            if df_alti and prime_basse:
                add("Win rate 50-60%: Win rate sufficiente ma servizio altalenante con troppi errori in battuta che regalano punti all'avversario.")
            elif df_alti:
                add("Win rate 50-60% Win rate sufficiente ma con troppi errori in battuta che regalano punti all'avversario.")
            elif prime_basse:
                add("Win rate 50-60%: Win rate sufficiente ma poca incisione in battuta, che porta il giocatore a chiudersi in difesa.")
            elif prime_alte and df_bassi:
                add("Win rate 50-60%: Win rate sufficiente e base servizio ottima, spinge molto sulla battuta ma serve un focus sulla costanza in game.")
            elif ace_bassi and (prime_ok or prime_alte) and (df_ok or df_bassi):
                add("Win rate 50-60%: Win rate sufficiente con una base di servizio ottima che non mira a punti facili con ace, ma ad un gioco più strategico.")
            else:
                add("Win rate 50-60%: Win rate sufficiente con statistiche nella media, serve un focus sul perfezionamento della strategia in campo per un miglioramento.")

        elif 60 <= winrate <= 75:
            if df_alti:
                add("Win rate 60-75%: Win rate molto alto dove il servizio è l'anello debole, l'alta media di doppi falli regala troppi punti agli avversari.")
            elif ace_alti:
                add("Win rate 60-75%: Win rate molto alto ed un ottimo servizio che fa leva sulla potenza e gli ace.")
            elif prime_alte and df_bassi and (ace_ok or ace_alti):
                add("Win rate 60-75%: Win rate molto alto e statistiche di servizio ottime, pochi doppi falli e tanti ace che assicurano una buona media di punti gratis a partita.")
            elif (prime_ok or prime_basse) and ace_bassi:
                add("Win rate 60-75%: Win rate molto alto ma è poco imbattante in battuta con una scarsa media di prime ed ace.")
            else:
                add("Win rate 60-75%: Win rate molto alto con un buon livello e statistiche nella media")

        elif winrate > 75:
            if df_alti:
                add("Win rate > 75: Win rate elevato ma limitato ancora dai troppi doppi falli che sono eccessivamente alti per questo livello.")
            elif prime_basse:
                add("Win rate > 75%: Win rate elevato, il giocatore domina il campo ma non la battuta.")
            elif (prime_ok or prime_alte) and df_bassi and ace_alti:
                add("Win rate > 75%: Win rate elevato e statistiche di servizio eccellenti,e prestazioni fuori scala con un alta media di ace e una bassa media di doppi falli.")
            elif (prime_ok or prime_alte) and df_bassi:
                add("Win rate > 75%: Win rate elevato e statistiche di servizio ottime, pochi doppi falli ed un'alta media di prime in campo.")
            elif ace_bassi and (prime_ok or prime_alte):
                add("Win rate > 75%: Win rate elevato e buona base di servizio con un'ottima media di prime in campo ma pochi ace che se migliorati potrebbero fare la differenza.")
            else:
                add("Win rate > 75%: Win rate elevato, con ottime statistiche.")

    if len(consigli) == 0:
        add("Dati tecnici insufficienti per consigli specifici.")

    return consigli


def crea_report_semplice(matches_giocatore_df, player_id):
    """
    Funzione principale da chiamare dal main.
    Ritorna un dizionario con tutte le info calcolate.
    """
    df = aggiungi_colonna_is_win(matches_giocatore_df, player_id)

    total, wins, losses, winrate = riepilogo_generale(df)
    per_surface = winrate_per_superficie(df)
    stats_servizio = statistiche_servizio_base(df, player_id)
    consigli = consigli_base(winrate, stats_servizio)

    return {
        "matches": total,
        "wins": wins,
        "losses": losses,
        "winrate_pct": winrate,
        "winrate_superficie": per_surface,
        "stats_servizio": stats_servizio,
        "consigli": consigli
    }
