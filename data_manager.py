# In questo file andremo a leggere e scrivere i dati dei file con Giocatori e Partite
import os
import pandas as pd



datadir = "tennis_atp"

# Funzione che controlla che la cartella del dataset esista
def controlla_cartella_dataset(datadir):
    if not os.path.isdir(datadir):
        raise FileNotFoundError()


# Funzione che cerca nella cartella dataset tutti i file del tipo: atp_matches_YYYY.csv e ritorna la lista degli anni disponibili (ordinata).
def lista_anni_disponibili(datadir):
    controlla_cartella_dataset(datadir)

# Definiamo pezzi fissi del nome file
    prefix = "atp_matches_"
    suffix = ".csv"

    anni = []
    for nome_file in os.listdir(datadir):
        # Esempio nome_file: "atp_matches_2024.csv"
        if nome_file.startswith(prefix) and nome_file.endswith(suffix):
            # Prende "2024"
            parte_anno = nome_file[len(prefix) : -len(suffix)] 
            # Qui controlla che siano 4 caratteri e siano numeri
            if len(parte_anno) == 4 and parte_anno.isdigit():
                # E converte il risultato in un int
                anni.append(int(parte_anno))

# Ordiniamo gli anni e li restituiamo
    anni.sort()
    return anni


# Funzione che carica il file atp_players.csv e restituisce un DataFrame pandas
def carica_players_atp_df(datadir):
    controlla_cartella_dataset(datadir)

# Costruisce un percorso corretto
    path = os.path.join(datadir, "atp_players.csv")
    if not os.path.isfile(path):
        raise FileNotFoundError()

    # Leggo il CSV
    df = pd.read_csv(path)

    # Alcune versioni del dataset usano name_first/name_last invece di first_name/last_name
    if "first_name" not in df.columns and "name_first" in df.columns:
        df = df.rename(columns={"name_first": "first_name"})

    if "last_name" not in df.columns and "name_last" in df.columns:
        df = df.rename(columns={"name_last": "last_name"})

    # Controllo minimo colonne indispensabili
    colonne_minime = {"player_id", "first_name", "last_name"}
    mancanti = colonne_minime - set(df.columns)
    if mancanti:
        raise ValueError()

    return df


# Funzione che carica e concatena i file degli anni richiesti e restituisce un DataFrame unico
def carica_matches_atp_df(anni, datadir):
    controlla_cartella_dataset(datadir)

    frames = []

# Crea il nome file dell'anno
    for year in anni:
        nome_file = "atp_matches_" + str(year) + ".csv"
        path = os.path.join(datadir, nome_file)

        if not os.path.isfile(path):
            raise FileNotFoundError()

# Legge ogni anno in un DataFrame e lo aggiunge a frames
        df_year = pd.read_csv(path, low_memory=False)
        frames.append(df_year)

    if len(frames) == 0:
        return pd.DataFrame()

# Unisce tutti i DataFrame in uno solo
    df_all = pd.concat(frames, ignore_index=True)

# Colonne minime per filtrare le partite di un giocatore
    colonne_minime = {"winner_id", "loser_id"}
    mancanti = colonne_minime - set(df_all.columns)
    if mancanti:
        raise ValueError()

    return df_all

