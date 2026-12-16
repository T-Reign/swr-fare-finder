import zipfile
import pandas as pd
import streamlit as st

# --- 1. CONFIG & LOADING ---
st.set_page_config(page_title="SWR Split & Long-Buying Finder", layout="wide")


@st.cache_data
def load_data():
    with zipfile.ZipFile("fares.zip", "r") as z:
        csv_files = [
            f
            for f in z.namelist()
            if f.endswith(".csv") and not f.startswith("__MACOSX")
        ]
        if not csv_files:
            st.error("No CSV file found inside fares.zip!")
            return pd.DataFrame()

        with z.open(csv_files[0]) as f:
            df = pd.read_csv(f)

    df.columns = df.columns.str.strip()
    df["FARE"] = pd.to_numeric(df["FARE"], errors="coerce") / 100

    if "TICKET_CODE" not in df.columns:
        df["TICKET_CODE"] = "N/A"
    else:
        df["TICKET_CODE"] = df["TICKET_CODE"].fillna("N/A")

    if "TICKET_TYPE_DESCRIPTION" not in df.columns:
        df["TICKET_TYPE_DESCRIPTION"] = df["TICKET_CODE"]
    else:
        df["TICKET_TYPE_DESCRIPTION"] = df["TICKET_TYPE_DESCRIPTION"].fillna("Unknown")

    for col in ["ORIGIN_CLEAN", "DEST_CLEAN"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    return df


SEQUENCES = {
        "South Western Main Line Via Woking": [
            "Weymouth", "Upwey", "Dorchester South", "Moreton (Dorset)", "Wool", "Wareham", "Holton Heath", "Hamworthy", "Poole", "Parkstone (Dorset)", "Branksome", "Bournemouth", "Pokesdown", "Christchurch", "Hinton Admiral", "New Milton", "Sway",
            "Brockenhurst", "Beaulieu Road", "Ashurst New Forest", "Totton", "Redbridge (Hants)", "Millbrook (Hants)", "Southampton Central", "St Denys", "Swaythling", "Southampton Airport Parkway", "Eastleigh", "Shawford", "Winchester", 
            "Micheldever", "Basingstoke", "Hook", "Winchfield", "Fleet", "Farnborough (Main)", "Brookwood", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Walton-On-Thames", "Hersham", "Esher", "Surbiton", "Berrylands", "New Malden",
            "Raynes Park", "Wimbledon", "Earlsfield", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
        "Lymington to Waterloo Via Woking": [
            "Lymington Pier", "Lymington Town", "Brockenhurst", "Beaulieu Road", "Ashurst New Forest", "Totton", "Redbridge (Hants)", "Millbrook (Hants)", "Southampton Central", "St Denys", "Swaythling", "Southampton Airport Parkway", "Eastleigh", "Shawford", "Winchester", 
            "Micheldever", "Basingstoke", "Hook", "Winchfield", "Fleet", "Farnborough (Main)", "Brookwood", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Walton-On-Thames", "Hersham", "Esher", "Surbiton", "Berrylands", "New Malden",
            "Raynes Park", "Wimbledon", "Earlsfield", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo"
        ],
        "Southampton Line Via Woking": [
            "Swanwick", "Bursledon", "Hamble", "Netley", "Sholing", "Woolston", "Bitterne", "St Denys", "Southampton Central", "St Denys", "Swaythling", "Southampton Airport Parkway", "Eastleigh", "Shawford", "Winchester", 
            "Micheldever", "Basingstoke", "Hook", "Winchfield", "Fleet", "Farnborough (Main)", "Brookwood", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Walton-On-Thames", "Hersham", "Esher", "Surbiton", "Berrylands", "New Malden",
            "Raynes Park", "Wimbledon", "Earlsfield", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
        "Romsey Rounders to Waterloo Via Winchester": [
            "Dean", "Mottisfont & Dunbridge", "Romsey", "Redbridge (Hants)", "Millbrook (Hants)", "Southampton Central", "St Denys", "Swaythling", "Southampton Airport Parkway", "Eastleigh", "Shawford", "Winchester", 
            "Micheldever", "Basingstoke", "Hook", "Winchfield", "Fleet", "Farnborough (Main)", "Brookwood", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Walton-On-Thames", "Hersham", "Esher", "Surbiton", "Berrylands", "New Malden",
            "Raynes Park", "Wimbledon", "Earlsfield", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
        "West of England Line Via Woking": [
            "Exeter St Davids", "Exeter Central", "Pinhoe", "Cranbrook", "Whimple", "Feniton", "Honiton", "Axminster", "Crewkerne", "Yeovil Junction", "Sherbourne", "Templecombe", "Gillingham (Dorset)", "Tisbury", "Salisbury", "Grateley", "Andover",
            "Whitchurch (Hants)", "Overton", "Basingstoke", "Hook", "Winchfield", "Fleet", "Farnborough (Main)", "Brookwood", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Walton-On-Thames", "Hersham", "Esher", "Surbiton", "Berrylands", "New Malden",
            "Raynes Park", "Wimbledon", "Earlsfield", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
        "Romsey Rounders to Waterloo via Andover": [
            "Chandler's Ford", "Romsey", "Mottisfont & Dunbridge", "Dean", "Salisbury", "Grateley", "Andover",
            "Whitchurch (Hants)", "Overton", "Basingstoke", "Hook", "Winchfield", "Fleet", "Farnborough (Main)", "Brookwood", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Walton-On-Thames", "Hersham", "Esher", "Surbiton", "Berrylands", "New Malden",
            "Raynes Park", "Wimbledon", "Earlsfield", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
        "Romsey Rounders to Eastleigh": [
            "Chandler's Ford", "Eastleigh"
        ],
        "Reading Line Via Twickenham": [
            "Reading", "Earley", "Winnersh Triangle", "Winnersh", "Wokingham", "Bracknell", "Martins Heron", "Ascot", "Sunningdale", "Longcross", "Virginia Water", "Egham", "Staines", "Ashford (Surrey)", "Feltham", "Whitton", "Twickenham", "St Margarets (London)",
            "Richmond (London)", "North Sheen", "Mortlake", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
         "Reading Line Via Brentford": [
            "Reading", "Earley", "Winnersh Triangle", "Winnersh", "Wokingham", "Bracknell", "Martins Heron", "Ascot", "Sunningdale", "Longcross", "Virginia Water", "Egham", "Staines", "Ashford (Surrey)", "Feltham", "Hounslow", "Isleworth", "Syon Lane", "Brentford",
             "Kew Bridge", "Chiswick", "Barnes Bridge", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
        "Winsdor Line Via Brentford": [
            "Windsor & Eton Riverside", "Datchet", "Sunneymeads", "Wraysbury", "Staines", "Ashford (Surrey)", "Feltham", "Hounslow", "Isleworth", "Syon Lane", "Brentford",
             "Kew Bridge", "Chiswick", "Barnes Bridge", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
        "Windsor Line Via Twickenham": [
            "Windsor & Eton Riverside", "Datchet", "Sunneymeads", "Wraysbury", "Staines", "Ashford (Surrey)", "Feltham", "Whitton", "Twickenham", "St Margarets (London)",
            "Richmond (London)", "North Sheen", "Mortlake", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
         "Weybridge Line Via Twickenham": [
            "Weybridge", "Addlestone", "Chertsey", "Virginia Water", "Egham", "Staines", "Ashford (Surrey)", "Feltham", "Whitton", "Twickenham", "St Margarets (London)",
            "Richmond (London)", "North Sheen", "Mortlake", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
         "Weybridge Line Via Brentford": [
            "Weybridge", "Addlestone", "Chertsey", "Virginia Water", "Egham", "Staines", "Ashford (Surrey)", "Feltham", "Hounslow", "Isleworth", "Syon Lane", "Brentford",
            "Kew Bridge", "Chiswick", "Barnes Bridge", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
        "Shepperton Line Via Twickenham": [
            "Shepperton", "Upper Halliford", "Sunbury", "Kempton Park", "Hampton (London)", "Fulwell", "Strawberry Hill", "Twickenham", "St Margarets (London)",
            "Richmond (London)", "North Sheen", "Mortlake", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
        "Shepperton Line Via Kingston": [
            "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Earlsfield", "Wimbledon", "Raynes Park", "New Malden", "Norbiton", "Kingston", "Hampton Wick", "Teddington", "Fulwell", "Hampton (London)", "Kempton Park", "Sunbury", "Upper Halliford",
            "Shepperton"
        ],
        "Chessington Line": [
            "London Zones 1-6", "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Earlsfield", "Wimbledon", "Raynes Park", "Motspur Park", "Malden Manor", "Tolworth", "Chessington North", "Chessington South"
        ],
        "Guildford Line via Epsom": [
            "London Zones 1-6", "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Earlsfield", "Wimbledon", "Raynes Park", "Motspur Park", "Worcester Park", "Stoneleigh", "Ewell West", "Epsom", "Ashtead", "Leatherhead", "Bookham", "Effingham Junction", "Horsley", 
            "Clandon", "London Road (Guildford)", "Guildford"
        ],
        "Guildford Line via Claygate": [
            "London Zones 1-6", "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Earlsfield", "Wimbledon", "Raynes Park", "New Malden", "Berrylands", "Surbiton", "Hinchley Wood", "Claygate", "Oxshott", "Cobham & D'Abernon", "Effingham Junction", "Horsley", 
            "Clandon", "London Road (Guildford)", "Guildford"
        ],
        "Hampton Court Line": [
            "London Zones 1-6", "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Earlsfield", "Wimbledon", "Raynes Park", "New Malden", "Berrylands", "Surbiton", "Thames Ditton", "Hampton Court"
        ],
        "Dorking Line": [
            "London Zones 1-6", "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Earlsfield", "Wimbledon", "Raynes Park", "Motspur Park", "Worcester Park", "Stoneleigh", "Ewell West", "Epsom", "Ashtead", "Leatherhead", "Box Hill & Westhumble", "Dorking"
        ],
        "Kingston Loop Via Twickenham": [
            "London Zones 1-6", "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Earlsfield", "Wimbledon", "Raynes Park", "New Malden", "Norbiton", "Kingston", "Hampton Wick", "Teddington", "Strawberry Hill", "Twickenham", "St Margarets (London)",
            "Richmond (London)", "North Sheen", "Mortlake", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo"
        ],
        "Hounslow Loop Via Twickenham": [
            "London Zones 1-6", "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Wandsworth Town", "Putney", "Barnes", "Barnes Bridge", "Chiswick", "Kew Bridge", "Brentford", "Syon Lane", "Isleworth", "Hounslow", "Whitton", "Twickenham", "St Margarets (London)",
            "Richmond (London)", "North Sheen", "Mortlake", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo"
        ],
        "Bagshot Line Via Twickenham": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash Vale", "Frimley", "Camberley", "Bagshot", "Ascot", "Sunningdale", "Longcross", "Virginia Water", "Egham", "Staines", "Ashford (Surrey)", "Feltham", "Whitton", "Twickenham", "St Margarets (London)",
            "Richmond (London)", "North Sheen", "Mortlake", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo"
        ],
         "Bagshot Line Via Brentford": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash Vale", "Frimley", "Camberley", "Bagshot", "Ascot", "Sunningdale", "Longcross", "Virginia Water", "Egham", "Staines", "Ashford (Surrey)", "Feltham", "Hounslow", "Isleworth", "Syon Lane", "Brentford",
             "Kew Bridge", "Chiswick", "Barnes Bridge", "Barnes", "Putney", "Wandsworth Town", "Clapham Junction", "Queenstown Road (Battersea)", "London Waterloo", "London Zones 1-6"
        ],
        "Portsmouth Direct Line": [
            "London Zones 1-6", "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Earlsfield", "Wimbledon", "Raynes Park", "New Malden", "Berrylands", "Surbiton", "Esher", "Hersham", "Walton-On-Thames", "Weybridge", "Byfleet & New Haw", "West Byfleet", "Woking", 
            "Worplesdon", "Guildford", "Farncombe", "Godalming", "Milford (Surrey)", "Witley", "Haslemere", "Liphook", "Liss", "Petersfield", "Rowlands Castle", "Havant", "Bedhampton", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ],
        "Portsmouth via Basingstoke Line": [
            "London Zones 1-6", "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Earlsfield", "Wimbledon", "Raynes Park", "New Malden", "Berrylands", "Surbiton", "Esher", "Hersham", "Walton-On-Thames", "Weybridge", "Byfleet & New Haw", "West Byfleet", "Woking", 
            "Brookwood", "Farnborough (Main)", "Fleet", "Winchfield", "Hook", "Basingstoke", "Micheldever", "Winchester", "Shawford", "Eastleigh", "Hedge End", "Botley", "Fareham", "Portchester", "Cosham", "Hilsea", "Fratton", "Portsmouth & Southsea", 
            "Portsmouth Harbour"
        ],
        "Alton Line": [
            "London Zones 1-6", "London Waterloo", "Queenstown Road (Battersea)", "Clapham Junction", "Earlsfield", "Wimbledon", "Raynes Park", "New Malden", "Berrylands", "Surbiton", "Esher", "Hersham", "Walton-On-Thames", "Weybridge", "Byfleet & New Haw", "West Byfleet", "Woking", 
            "Brookwood", "Ash Vale", "Aldershot", "Farnham", "Bentley (Hants)", "Alton"
        ],
        "Reading Line to Alton via Ascot": [
            "Reading", "Earley", "Winnersh Triangle", "Winnersh", "Wokingham", "Bracknell", "Martins Heron", "Ascot", "Bagshot", "Camberley", "Frimley", "Ash Vale", "Aldershot", "Farnham", "Bentley (Hants)", "Alton"
        ],
        "Reading Line to Alton via Ash": [
            "Reading", "Earley", "Winnersh Triangle", "Winnersh", "Wokingham", "Crowthorne", "Sandhurst", "Blackwater", "Ash", "Aldershot", "Farnham", "Bentley (Hants)", "Alton"
        ],
        "West of England Line to Portsmouth Line via Woking": [
            "Exeter St Davids", "Exeter Central", "Pinhoe", "Cranbrook", "Whimple", "Feniton", "Honiton", "Axminster", "Crewkerne", "Yeovil Junction", "Sherbourne", "Templecombe", "Gillingham (Dorset)", "Tisbury", "Salisbury", "Grateley", "Andover",
            "Whitchurch (Hants)", "Overton", "Basingstoke", "Hook", "Winchfield", "Fleet", "Farnborough (Main)", "Brookwood", "Woking", "Worplesdon", "Guildford", "Farncombe", "Godalming", "Milford (Surrey)", "Witley", "Haslemere", "Liphook", "Liss", "Petersfield", 
            "Rowlands Castle", "Havant", "Bedhampton", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ],
        "West of England Line to Alton Line via Woking": [
            "Exeter St Davids", "Exeter Central", "Pinhoe", "Cranbrook", "Whimple", "Feniton", "Honiton", "Axminster", "Crewkerne", "Yeovil Junction", "Sherbourne", "Templecombe", "Gillingham (Dorset)", "Tisbury", "Salisbury", "Grateley", "Andover",
            "Whitchurch (Hants)", "Overton", "Basingstoke", "Hook", "Winchfield", "Fleet", "Farnborough (Main)", "Brookwood", "Woking", "Brookwood", "Ash Vale", "Aldershot", "Farnham", "Bentley (Hants)", "Alton"
        ],
        "South Western Main Line & PDL": [
            "Weymouth", "Upwey", "Dorchester South", "Moreton (Dorset)", "Wool", "Wareham", "Holton Heath", "Hamworthy", "Poole", "Parkstone (Dorset)", "Branksome", "Bournemouth", "Pokesdown", "Christchurch", "Hinton Admiral", "New Milton", "Sway",
            "Brockenhurst", "Beaulieu Road", "Ashurst New Forest", "Totton", "Redbridge (Hants)", "Millbrook (Hants)", "Southampton Central", "St Denys", "Swaythling", "Southampton Airport Parkway", "Eastleigh", "Shawford", "Winchester", 
            "Micheldever", "Basingstoke", "Hook", "Winchfield", "Fleet", "Farnborough (Main)", "Brookwood", "Woking", "Worplesdon", "Guildford", "Farncombe", "Godalming", "Milford (Surrey)", "Witley", "Haslemere", "Liphook", "Liss", "Petersfield", 
            "Rowlands Castle", "Havant", "Bedhampton", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ],
        "Alton & PDL Lines": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash Vale", "Brookwood", "Woking", "Worplesdon", "Guildford", "Farncombe", "Godalming", "Milford (Surrey)", "Witley", "Haslemere", "Liphook", "Liss", "Petersfield", 
            "Rowlands Castle", "Havant", "Bedhampton", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ],
        "Ash & PDL Lines": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash", "Wanborough", "Guildford", "Farncombe", "Godalming", "Milford (Surrey)", "Witley", "Haslemere", "Liphook", "Liss", "Petersfield", 
            "Rowlands Castle", "Havant", "Bedhampton", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ],
        "Ascot to PDL Lines via Aldershot": [
            "Ascot", "Bagshot", "Camberley", "Frimley", "Ash Vale", "Aldershot", "Ash", "Wanborough", "Guildford", "Farncombe", "Godalming", "Milford (Surrey)", "Witley", "Haslemere", "Liphook", "Liss", "Petersfield", 
            "Rowlands Castle", "Havant", "Bedhampton", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ],
        "Ascot to PDL Lines via Brookwood": [
            "Ascot", "Bagshot", "Camberley", "Frimley", "Ash Vale", "Brookwood", "Woking", "Worplesdon", "Guildford", "Farncombe", "Godalming", "Milford (Surrey)", "Witley", "Haslemere", "Liphook", "Liss", "Petersfield", 
            "Rowlands Castle", "Havant", "Bedhampton", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ],
        "Bracknell to PDL Lines via Addlestone": [
            "Bracknell", "Martins Heron", "Ascot", "Sunningdale", "Longcross", "Virginia Water", "Addlestone", "Chertsey", "Weybridge", "Byfleet & New Haw", "West Byfleet", "Woking", "Worplesdon", "Guildford", "Farncombe", "Godalming", "Milford (Surrey)",
            "Witley", "Haslemere", "Liphook", "Liss", "Petersfield", "Rowlands Castle", "Havant", "Bedhampton", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ],
        "Reading to PDL Line via Blackwater": [
            "Reading", "Earley", "Winnersh Triangle", "Winnersh", "Wokingham", "Ash", "Wanborough", "Guildford", "Farncombe", "Godalming", "Milford (Surrey)", "Witley", "Haslemere", "Liphook", "Liss", "Petersfield", 
            "Rowlands Castle", "Havant", "Bedhampton", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ],
        "Ascot to PDL Line via Blackwater": [
            "Ascot", "Martins Heron", "Bracknell", "Wokingham", "Ash", "Wanborough", "Guildford", "Farncombe", "Godalming", "Milford (Surrey)", "Witley", "Haslemere", "Liphook", "Liss", "Petersfield", 
            "Rowlands Castle", "Havant", "Bedhampton", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ],
        "Reading to Epsom via Blackwater": [
            "Reading", "Earley", "Winnersh Triangle", "Winnersh", "Wokingham", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Bookham", "Leatherhead", "Ashtead", "Epsom"
        ],
        "Reading to Dorking via Blackwater": [
            "Reading", "Earley", "Winnersh Triangle", "Winnersh", "Wokingham", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Bookham", "Leatherhead", "Box Hill & Westhumble", "Dorking"
        ],
        "Ascot to Epsom via Blackwater": [
            "Ascot", "Martins Heron", "Bracknell", "Wokingham", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Bookham", "Leatherhead", "Ashtead", "Epsom"
        ],
        "Ascot to Dorking via Blackwater": [
            "Ascot", "Martins Heron", "Bracknell", "Wokingham", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Bookham", "Leatherhead", "Box Hill & Westhumble", "Dorking"
        ],
        "Ascot to Epsom via Aldershot": [
            "Ascot", "Bagshot", "Camberley", "Frimley", "Ash Vale", "Aldershot", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Bookham", "Leatherhead", "Ashtead", "Epsom"
        ],
        "Ascot to Dorking via Aldershot": [
            "Ascot", "Bagshot", "Camberley", "Frimley", "Ash Vale", "Aldershot", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Bookham", "Leatherhead", "Box Hill & Westhumble", "Dorking"
        ],
        "Reading to Surbiton via Clandon": [
            "Reading", "Earley", "Winnersh Triangle", "Winnersh", "Wokingham", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Cobham & Stoke D'Abernon", "Oxshott", "Claygate", "Hinchley Wood", "Surbiton"
        ],
        "Reading to Surbiton via Woking": [
            "Reading", "Earley", "Winnersh Triangle", "Winnersh", "Wokingham", "Ash", "Wanborough", "Guildford", "Worplesdon", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Walton-On-Thames", "Hersham", "Esher", "Surbiton"
        ],
        "Ascot to Hinchley Wood via Clandon": [
            "Ascot", "Bagshot", "Camberley", "Frimley", "Ash Vale", "Aldershot", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Cobham & Stoke D'Abernon", "Oxshott", "Claygate", "Hinchley Wood"
        ],
        "Ascot to Oxshott via Woking": [
            "Ascot", "Bagshot", "Camberley", "Frimley", "Ash Vale", "Brookwood", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Walton-On-Thames", "Hersham", "Esher", "Surbiton", "Hincley Wood", "Claygate", "Oxshott"
        ],
        "Alton to Hinchley Wood via Clandon": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Cobham & Stoke D'Abernon", "Oxshott", "Claygate", "Hinchley Wood"
        ],
        "Alton to Oxshott via Woking": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash Vale", "Brookwood", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Walton-On-Thames", "Hersham", "Esher", "Surbiton", "Hincley Wood", "Claygate", "Oxshott"
        ],
        "Alton to Epsom via Guildford": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Bookham", "Leatherhead", "Ashtead", "Epsom"
        ],
        "Alton to Dorking via Guildford": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash", "Wanborough", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Bookham", "Leatherhead", "Box Hill & Westhumble", "Dorking"
        ],
        "Alton to Chertsey via Brookwood": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash Vale", "Brookwood", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Addlestone", "Chertsey"
        ],
        "Alton to Addlestone via Ascot": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash Vale", "Frimley", "Camberley", "Bagshot", "Ascot", "Sunningdale", "Longcross", "Virginia Water", "Chertsey", "Addlestone"
        ],
        "Ash to Chertsey via Guildford": [
            "Ash", "Wanborough", "Guildford", "Worplesdon", "Woking", "West Byfleet", "Byfleet & New Haw", "Weybridge", "Addlestone", "Chertsey"
        ],
        "Wanborough to Addlestone via Bagshot": [
            "Wanborough", "Ash", "Aldershot", "Ash Vale", "Frimley", "Camberley", "Bagshot", "Ascot", "Sunningdale", "Longcross", "Virginia Water", "Chertsey", "Addlestone"
        ],
        "Worplesdon to Alton via Guildford": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash", "Wanborough", "Guildford", "Worplesdon"
        ],
        "Worplesdon to Alton via Brookwood": [
            "Alton", "Bentley (Hants)", "Farnham", "Aldershot", "Ash Vale", "Brookwood", "Woking", "Worplesdon"
        ],
        "Worplesdon to Ascot via Guildford": [
            "Ascot", "Bagshot", "Camberley", "Frimley", "Ash Vale", "Aldershot", "Ash", "Wanborough", "Guildford", "Worplesdon"
        ],
        "Worplesdon to Ascot via Brookwood": [
            "Ascot", "Bagshot", "Camberley", "Frimley", "Ash Vale", "Brookwood", "Woking", "Worplesdon"
        ],
        "Worplesdon to Epsom via Aldershot": [
            "Worplesdon", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Bookham", "Leatherhead", "Ashtead", "Epsom"
        ],
        "Worplesdon to Dorking via Aldershot": [
            "Worplesdon", "Guildford", "London Road (Guildford)", "Clandon", "Horsley", "Effingham Junction", "Bookham", "Leatherhead", "Box Hill & Westhumble", "Dorking"
        ],
        "Weymouth to Portsmouth Line via Fratton": [
            "Weymouth", "Upwey", "Dorchester South", "Moreton (Dorset)", "Wool", "Wareham", "Holton Heath", "Hamworthy", "Poole", "Parkstone (Dorset)", "Branksome", "Bournemouth", "Pokesdown", "Christchurch", "Hinton Admiral", "New Milton", "Sway",
            "Brockenhurst", "Beaulieu Road", "Ashurst New Forest", "Totton", "Redbridge (Hants)", "Millbrook (Hants)", "Southampton Central", "St Denys", "Bitterne", "Woolston", "Sholing", "Netley", "Hamble", "Bursledon", "Swanwick", "Fareham", "Portchester", 
            "Cosham", "Hilsea", "Fratton", "Portsmouth & Southsea", "Portsmouth Harbour"
        ]
    }

def norm_station(name: str) -> str:
    return str(name).strip().upper()


def get_directed_corridor_stations(origin: str, destination: str, sequences: dict):
    """
    Returns ordered stations strictly in the travel direction from origin to destination
    (where index of origin < index of destination in the sequence).
    """
    o_norm = norm_station(origin)
    d_norm = norm_station(destination)
    ordered = []
    seen = set()
    matched_routes = []

    for route_name, stations in sequences.items():
        s_norm = [norm_station(s) for s in stations]
        if o_norm in s_norm and d_norm in s_norm:
            i_o = s_norm.index(o_norm)
            i_d = s_norm.index(d_norm)
            if i_o < i_d:
                matched_routes.append(route_name)
                for stn in stations[i_o : i_d + 1]:
                    key = norm_station(stn)
                    if key not in seen:
                        seen.add(key)
                        ordered.append(stn)

    return ordered, matched_routes


def get_directed_neighbor_stations(origin: str, destination: str, sequences: dict):
    """
    Finds stations 1 stop before origin and 1 stop beyond destination strictly
    in the travel direction (i_o < i_d).
    """
    o_norm = norm_station(origin)
    d_norm = norm_station(destination)
    before_origin = []
    beyond_dest = []
    seen_before = set()
    seen_beyond = set()

    for route_name, stations in sequences.items():
        s_norm = [norm_station(s) for s in stations]
        if o_norm not in s_norm or d_norm not in s_norm:
            continue

        i_o = s_norm.index(o_norm)
        i_d = s_norm.index(d_norm)

        if i_o >= i_d:
            continue

        prev_idx = i_o - 1
        next_idx = i_d + 1

        if 0 <= prev_idx < len(stations):
            cand = stations[prev_idx]
            key = (route_name, norm_station(cand))
            if key not in seen_before:
                seen_before.add(key)
                before_origin.append({"route": route_name, "station": cand})

        if 0 <= next_idx < len(stations):
            cand = stations[next_idx]
            key = (route_name, norm_station(cand))
            if key not in seen_beyond:
                seen_beyond.add(key)
                beyond_dest.append({"route": route_name, "station": cand})

    return before_origin, beyond_dest


def find_fare(df: pd.DataFrame, orig: str, dest: str, ticket_codes: list[str]):
    """Returns cheapest matching row (Series) or None for a given origin, destination, and ticket code list."""
    if not ticket_codes:
        return None
    sub = df[
        (df["ORIGIN_CLEAN"].str.upper() == norm_station(orig))
        & (df["DEST_CLEAN"].str.upper() == norm_station(dest))
        & (df["TICKET_CODE"].isin(ticket_codes))
    ].dropna(subset=["FARE"])
    if sub.empty:
        return None
    return sub.loc[sub["FARE"].idxmin()]


def build_corridor_fare_table(df: pd.DataFrame, stations: list[str], ticket_codes: list[str], mode: str):
    """
    mode == 'from_origin': stations[0] -> each station in stations
    mode == 'to_dest': each station in stations -> stations[-1]
    """
    if len(stations) < 2:
        return pd.DataFrame()

    anchor_origin = stations[0]
    anchor_dest = stations[-1]
    rows = []

    for idx, stn in enumerate(stations):
        if mode == "from_origin":
            o_stn, d_stn = anchor_origin, stn
            stop_label = f"{idx} stop(s) from origin"
        else:
            o_stn, d_stn = stn, anchor_dest
            stop_label = f"{len(stations) - 1 - idx} stop(s) to destination"

        match = find_fare(df, o_stn, d_stn, ticket_codes)
        if match is not None:
            rows.append(
                {
                    "Order": idx + 1,
                    "Station": stn,
                    "Origin": o_stn,
                    "Destination": d_stn,
                    "Fare (£)": round(float(match["FARE"]), 2),
                    "Ticket": f"{match['TICKET_TYPE_DESCRIPTION']} ({match['TICKET_CODE']})",
                    "Route": str(match.get("ROUTE_DESCRIPTION", "N/A")).strip(),
                    "Stop Offset": stop_label,
                }
            )
        else:
            rows.append(
                {
                    "Order": idx + 1,
                    "Station": stn,
                    "Origin": o_stn,
                    "Destination": d_stn,
                    "Fare (£)": None,
                    "Ticket": "No fare found",
                    "Route": "-",
                    "Stop Offset": stop_label,
                }
            )

    return pd.DataFrame(rows)


def format_fares(table):
    """Format currency columns for display without changing numeric values."""
    currency_cols = [
        col for col in table.columns
        if "Fare (£)" in col or "Saving vs Main Ref (£)" in col
    ]
    return table.style.format(
        {col: "£{:,.2f}" for col in currency_cols},
        na_rep="-"
    )


df = load_data()

# --- THE UI DISPLAY ---
col1, col2 = st.columns([1, 5])
with col1:
    st.image("SWR_Logo.png", width=100)
with col2:
    st.markdown("# Split-Ticket & Long-Buying Fare Finder")
    st.caption("Commercial Development Prototype for the Data Team")

st.divider()

# --- 2. SIDEBAR SEARCH & PAGE NAVIGATION ---
st.sidebar.header("Navigation & Search")
page = st.sidebar.radio(
    "Page",
    ["Split-Ticket Finder", "Long-Buying Finder"],
    index=0,
)

st.sidebar.divider()
st.sidebar.header("Search Bar (SWR Only)")

origins = df["ORIGIN_CLEAN"].dropna().unique() if not df.empty and "ORIGIN_CLEAN" in df.columns else []
destinations = df["DEST_CLEAN"].dropna().unique() if not df.empty and "DEST_CLEAN" in df.columns else []
all_stations = sorted([str(s) for s in (set(origins) | set(destinations)) if s])

if "flip_count" not in st.session_state:
    st.session_state.flip_count = 0
if "origin_val" not in st.session_state:
    st.session_state.origin_val = (
        "London Waterloo" if "London Waterloo" in all_stations else (all_stations[0] if all_stations else None)
    )
if "dest_val" not in st.session_state:
    st.session_state.dest_val = (
        all_stations[1] if len(all_stations) > 1 else (all_stations[0] if all_stations else None)
    )
if "selected_tickets_memory" not in st.session_state:
    st.session_state.selected_tickets_memory = None

if not all_stations or df.empty:
    st.sidebar.error("No station or fare data found!")
    origin, destination, ticket_filter, lock_baseline = None, None, [], False
    full_combination_mode = False
    label_to_code, code_to_label, ticket_options, selected_labels = {}, {}, [], []
else:
    o_idx = all_stations.index(st.session_state.origin_val) if st.session_state.origin_val in all_stations else 0
    d_idx = (
        all_stations.index(st.session_state.dest_val)
        if st.session_state.dest_val in all_stations
        else (1 if len(all_stations) > 1 else 0)
    )

    origin = st.sidebar.selectbox(
        "Origin Station",
        all_stations,
        index=o_idx,
        key=f"origin_box_{st.session_state.flip_count}",
    )
    destination = st.sidebar.selectbox(
        "Destination Station",
        all_stations,
        index=d_idx,
        key=f"dest_box_{st.session_state.flip_count}",
    )

    if st.sidebar.button("⇅ Reverse Journey"):
        if "ticket_type_search" in st.session_state:
            st.session_state.selected_tickets_memory = st.session_state.ticket_type_search
        st.session_state.origin_val = destination
        st.session_state.dest_val = origin
        st.session_state.flip_count += 1
        st.rerun()

    st.sidebar.divider()

    ticket_data = df[["TICKET_TYPE_DESCRIPTION", "TICKET_CODE"]].drop_duplicates().dropna()
    label_to_code = {}
    code_to_label = {}
    for _, row in ticket_data.iterrows():
        code = str(row["TICKET_CODE"]).strip()
        desc = str(row["TICKET_TYPE_DESCRIPTION"]).strip()
        if not code.startswith(("1", "2")):
            lbl = f"{desc} ({code})"
            label_to_code[lbl] = code
            code_to_label[code] = lbl

    ticket_options = sorted(label_to_code.keys())

    if st.session_state.selected_tickets_memory is None:
        st.session_state.selected_tickets_memory = (
            ticket_options[:2] if len(ticket_options) >= 2 else ticket_options
        )

    selected_labels = st.sidebar.multiselect(
        "Ticket Types (Main / Reference)",
        options=ticket_options,
        default=st.session_state.selected_tickets_memory,
        key="ticket_type_search",
    )

    lock_baseline = st.sidebar.toggle("🔒 Lock Base Fare", key="lock_base_toggle")
    full_combination_mode = st.sidebar.toggle(
        "Show All Ticket Combinations",
        help="Includes all product mixes (e.g. SDR+CDR, SDR+SDR), not just the cheapest per leg",
    )

    ticket_filter = [label_to_code[lbl] for lbl in selected_labels if lbl in label_to_code]


# ==============================================================================
# PAGE 1: SPLIT-TICKET FINDER (YOUR EXISTING LOGIC)
# ==============================================================================
if page == "Split-Ticket Finder":
    if origin and destination and ticket_filter:
        if lock_baseline:
            baseline_ticket = ticket_filter[0]
            direct_df = df[df["TICKET_CODE"] == baseline_ticket]
        else:
            direct_df = df[df["TICKET_CODE"].isin(ticket_filter)]

        direct_fare_row = direct_df[
            (direct_df["ORIGIN_CLEAN"] == origin) & (direct_df["DEST_CLEAN"] == destination)
        ]

        if direct_fare_row.empty:
            st.warning(f"No direct fare found from {origin} to {destination}.")
        else:
            best_direct = direct_fare_row.loc[direct_fare_row["FARE"].idxmin()]
            direct_fare = float(best_direct["FARE"])
            target_ticket_code = best_direct["TICKET_CODE"]
            route_desc = str(best_direct.get("ROUTE_DESCRIPTION", "ANY PERMITTED")).strip().upper()

            st.subheader(f"Direct Journey: {origin} to {destination}")
            lock_status = " (LOCKED)" if lock_baseline else ""
            st.metric(
                f"Direct Base Fare{lock_status}",
                f"£{direct_fare:.2f}",
                help=(
                    f"Reference: {best_direct['TICKET_TYPE_DESCRIPTION']} ({target_ticket_code}) "
                    f"| Route: {route_desc}"
                ),
            )

            st.divider()
            st.subheader(f"Potential Split Opportunities: {origin} to {destination}")

            valid_split_stations = set()
            direct_match_found = False

            for _, station_list in SEQUENCES.items():
                seq_upper = [norm_station(s) for s in station_list]
                if norm_station(origin) in seq_upper and norm_station(destination) in seq_upper:
                    idx1 = seq_upper.index(norm_station(origin))
                    idx2 = seq_upper.index(norm_station(destination))
                    start_idx, end_idx = min(idx1, idx2), max(idx1, idx2)
                    valid_split_stations.update(station_list[start_idx + 1 : end_idx])
                    direct_match_found = True

            if not direct_match_found:
                for _, seq1_list in SEQUENCES.items():
                    seq1_upper = [norm_station(s) for s in seq1_list]
                    if norm_station(origin) in seq1_upper:
                        for _, seq2_list in SEQUENCES.items():
                            seq2_upper = [norm_station(s) for s in seq2_list]
                            if norm_station(destination) in seq2_upper:
                                common_interchanges = set(seq1_upper).intersection(set(seq2_upper))
                                for interchange in common_interchanges:
                                    idx_orig = seq1_upper.index(norm_station(origin))
                                    idx_int1 = seq1_upper.index(interchange)
                                    s1, e1 = min(idx_orig, idx_int1), max(idx_orig, idx_int1)
                                    valid_split_stations.update(seq1_list[s1 + 1 : e1])

                                    idx_int2 = seq2_upper.index(interchange)
                                    idx_dest = seq2_upper.index(norm_station(destination))
                                    s2, e2 = min(idx_int2, idx_dest), max(idx_int2, idx_dest)
                                    valid_split_stations.update(seq2_list[s2 + 1 : e2])

                                    valid_split_stations.add(seq2_list[idx_int2])
                                    valid_split_stations.add(interchange)

            valid_split_stations = {
                s.strip()
                .title()
                .replace(" And ", " & ")
                .replace("(Hants)", "(Hants)")
                .replace("(Dorset)", "(Dorset)")
                .replace("(London)", "(London)")
                for s in valid_split_stations
            }

            filtered_df = df[df["TICKET_CODE"].isin(ticket_filter)]
            results = []

            for split_station in valid_split_stations:
                l1_data = filtered_df[
                    (filtered_df["ORIGIN_CLEAN"].str.upper() == norm_station(origin))
                    & (filtered_df["DEST_CLEAN"].str.upper() == norm_station(split_station))
                ]
                l2_data = filtered_df[
                    (filtered_df["ORIGIN_CLEAN"].str.upper() == norm_station(split_station))
                    & (filtered_df["DEST_CLEAN"].str.upper() == norm_station(destination))
                ]

                if full_combination_mode:
                    for _, l1 in l1_data.iterrows():
                        for _, l2 in l2_data.iterrows():
                            total_split = float(l1["FARE"]) + float(l2["FARE"])
                            saving = direct_fare - total_split
                            if saving > 0.01:
                                results.append(
                                    {
                                        "Split At": split_station,
                                        "Leg 1": f"£{l1['FARE']:.2f} ({l1['TICKET_TYPE_DESCRIPTION']}/{l1['TICKET_CODE']})",
                                        "Leg 2": f"£{l2['FARE']:.2f} ({l2['TICKET_TYPE_DESCRIPTION']}/{l2['TICKET_CODE']})",
                                        "Total Price": f"£{total_split:.2f}",
                                        "Saving": f"£{saving:.2f}",
                                        "RawSaving": saving,
                                    }
                                )
                else:
                    if l1_data.empty or l2_data.empty:
                        continue
                    best_l1 = l1_data.loc[l1_data["FARE"].idxmin()]
                    best_l2 = l2_data.loc[l2_data["FARE"].idxmin()]
                    total_split = float(best_l1["FARE"]) + float(best_l2["FARE"])
                    saving = direct_fare - total_split
                    if saving > 0.01:
                        results.append(
                            {
                                "Split At": split_station,
                                "Leg 1": f"£{best_l1['FARE']:.2f} ({best_l1['TICKET_TYPE_DESCRIPTION']}/{best_l1['TICKET_CODE']})",
                                "Leg 2": f"£{best_l2['FARE']:.2f} ({best_l2['TICKET_TYPE_DESCRIPTION']}/{best_l2['TICKET_CODE']})",
                                "Total Price": f"£{total_split:.2f}",
                                "Saving": f"£{saving:.2f}",
                                "RawSaving": saving,
                            }
                        )

            if results:
                results_df = pd.DataFrame(results).sort_values("RawSaving", ascending=False)
                if full_combination_mode:
                    results_df = results_df.drop_duplicates(subset=["Split At", "Leg 1", "Leg 2"])
                st.dataframe(results_df.drop(columns=["RawSaving"]), use_container_width=True, hide_index=True)
                st.success(f"Found {len(results_df)} split opportunities")
            else:
                st.info("No Split-Ticketing Opportunities Found :)")


# ==============================================================================
# PAGE 2: LONG-BUYING FINDER
# ==============================================================================
elif page == "Long-Buying Finder":
    st.subheader(f"Long-Buying Finder: {origin} → {destination}")

    if origin and destination and ticket_filter:
        # 1. Baseline reference fare for origin -> destination using the main sidebar ticket selection
        ref_codes = [ticket_filter[0]] if lock_baseline else ticket_filter
        ref_match = find_fare(df, origin, destination, ref_codes)

        if ref_match is None:
            st.warning(
                f"No reference fare found for {origin} → {destination} using your main ticket selection."
            )
        else:
            ref_fare = float(ref_match["FARE"])
            ref_label = f"{ref_match['TICKET_TYPE_DESCRIPTION']} ({ref_match['TICKET_CODE']})"

            # 2. Mini-filter: follows main filter by default, or uses a sticky custom ticket product
            st.markdown("### Long-Buying Mini-Filter & Corridor Tables")
            ctrl_col1, ctrl_col2 = st.columns([1, 2])
            with ctrl_col1:
                use_custom_mini_filter = st.toggle(
                    "Use Custom Long-Buying Ticket",
                    value=False,
                    key="lb_custom_toggle",
                    help=(
                        "Off = tracks your main sidebar ticket selection automatically. "
                        "On = lets you test a specific product (e.g. Off-Peak Return) against your main reference fare, "
                        "and stays selected as you browse stations."
                    ),
                )

            with ctrl_col2:
                default_main_labels = [code_to_label[c] for c in ticket_filter if c in code_to_label]
                if use_custom_mini_filter:
                    if "lb_mini_filter_selection" not in st.session_state:
                        off_peak_matches = [
                            lbl for lbl in ticket_options if "OFF-PEAK RETURN" in lbl.upper()
                        ]
                        st.session_state.lb_mini_filter_selection = (
                            [off_peak_matches[0]]
                            if off_peak_matches
                            else (default_main_labels if default_main_labels else ticket_options[:1])
                        )

                    mini_selected_labels = st.multiselect(
                        "Mini-Filter Ticket Type(s) (Long-Buying & Corridor Tables)",
                        options=ticket_options,
                        key="lb_mini_filter_selection",
                    )
                    active_lb_codes = [
                        label_to_code[lbl] for lbl in mini_selected_labels if lbl in label_to_code
                    ]
                    active_filter_desc = (
                        ", ".join(mini_selected_labels) if mini_selected_labels else "None"
                    )
                else:
                    active_lb_codes = ticket_filter
                    active_filter_desc = ", ".join(default_main_labels)
                    st.caption(f"Following main ticket selection: **{active_filter_desc}**")

            m_col1, m_col2 = st.columns(2)
            with m_col1:
                st.metric(
                    "Main Reference Fare",
                    f"£{ref_fare:.2f}",
                    help=f"{origin} → {destination} | {ref_label}",
                )
            with m_col2:
                st.metric(
                    "Active Long-Buying Product(s)",
                    active_filter_desc,
                    help="Compared against your Main Reference Fare (£ lower = cheaper).",
                )

            st.divider()

            # 3. Adjacent station check (1 stop before origin & 1 stop beyond destination in travel direction)
            st.markdown("### Adjacent Stations (1 Stop Before Origin & 1 Stop Beyond Destination)")
            before_origin, beyond_dest = get_directed_neighbor_stations(origin, destination, SEQUENCES)

            if not active_lb_codes:
                st.info("Select at least one ticket type in the mini-filter above.")
            else:
                neighbor_rows = []
                cheaper_count = 0

                for item in before_origin:
                    cand_orig = item["station"]
                    match = find_fare(df, cand_orig, destination, active_lb_codes)
                    if match is not None:
                        cand_fare = float(match["FARE"])
                        diff = ref_fare - cand_fare
                        is_cheaper = diff > 0.005
                        if is_cheaper:
                            cheaper_count += 1
                        neighbor_rows.append(
                            {
                                "Direction": "1 Stop Before Origin",
                                "Route": item["route"],
                                "Journey": f"{cand_orig} → {destination}",
                                "Candidate Fare (£)": round(cand_fare, 2),
                                "Main Ref Fare (£)": round(ref_fare, 2),
                                "Saving vs Main Ref (£)": round(diff, 2),
                                "Cheaper?": "✅ CHEAPER" if is_cheaper else "No",
                                "Ticket": f"{match['TICKET_TYPE_DESCRIPTION']} ({match['TICKET_CODE']})",
                            }
                        )
                    else:
                        neighbor_rows.append(
                            {
                                "Direction": "1 Stop Before Origin",
                                "Route": item["route"],
                                "Journey": f"{cand_orig} → {destination}",
                                "Candidate Fare (£)": None,
                                "Main Ref Fare (£)": round(ref_fare, 2),
                                "Saving vs Main Ref (£)": None,
                                "Cheaper?": "No fare found",
                                "Ticket": "-",
                            }
                        )

                for item in beyond_dest:
                    cand_dest = item["station"]
                    match = find_fare(df, origin, cand_dest, active_lb_codes)
                    if match is not None:
                        cand_fare = float(match["FARE"])
                        diff = ref_fare - cand_fare
                        is_cheaper = diff > 0.005
                        if is_cheaper:
                            cheaper_count += 1
                        neighbor_rows.append(
                            {
                                "Direction": "1 Stop Beyond Destination",
                                "Route": item["route"],
                                "Journey": f"{origin} → {cand_dest}",
                                "Candidate Fare (£)": round(cand_fare, 2),
                                "Main Ref Fare (£)": round(ref_fare, 2),
                                "Saving vs Main Ref (£)": round(diff, 2),
                                "Cheaper?": "✅ CHEAPER" if is_cheaper else "No",
                                "Ticket": f"{match['TICKET_TYPE_DESCRIPTION']} ({match['TICKET_CODE']})",
                            }
                        )
                    else:
                        neighbor_rows.append(
                            {
                                "Direction": "1 Stop Beyond Destination",
                                "Route": item["route"],
                                "Journey": f"{origin} → {cand_dest}",
                                "Candidate Fare (£)": None,
                                "Main Ref Fare (£)": round(ref_fare, 2),
                                "Saving vs Main Ref (£)": None,
                                "Cheaper?": "No fare found",
                                "Ticket": "-",
                            }
                        )

                if not neighbor_rows:
                    st.info(
                        "No adjacent stations found in `SEQUENCES` in the travel direction for this pair."
                    )
                else:
                    nb_df = pd.DataFrame(neighbor_rows)

                    def highlight_cheaper(row):
                        if row.get("Cheaper?") == "✅ CHEAPER":
                            return ["background-color: #d4edda; color: #155724; font-weight: bold"] * len(row)
                        return [""] * len(row)

                    st.dataframe(
                        format_fares(nb_df).apply(highlight_cheaper, axis=1),
                        use_container_width=True,
                        hide_index=True,
                    )
                    if cheaper_count > 0:
                        st.success(
                            f"Found {cheaper_count} cheaper long-buying opportunity/opportunities."
                        )
                    else:
                        st.info("No cheaper adjacent-station long-buying fares found.")

            st.divider()

            # 4. Two ordered tables along the corridor in the travel direction
            st.markdown("### Stations Along Route (In Direction of Travel)")
            corridor_stations, matched_routes = get_directed_corridor_stations(
                origin, destination, SEQUENCES
            )

            if not matched_routes or len(corridor_stations) < 2:
                st.info(
                    "Could not find a directed sequence in `SEQUENCES` where Origin appears before Destination."
                )
            else:
                st.caption(f"Matched route sequence(s): **{', '.join(matched_routes)}**")
                table_codes = active_lb_codes if active_lb_codes else ticket_filter

                t1_col, t2_col = st.columns(2)
                with t1_col:
                    st.markdown(f"#### From `{origin}` to Stations Along Route")
                    tbl_from_origin = build_corridor_fare_table(
                        df, corridor_stations, table_codes, mode="from_origin"
                    )
                    st.dataframe(format_fares(tbl_from_origin), use_container_width=True, hide_index=True)

                with t2_col:
                    st.markdown(f"#### From Stations Along Route to `{destination}`")
                    tbl_to_dest = build_corridor_fare_table(
                        df, corridor_stations, table_codes, mode="to_dest"
                    )
                    st.dataframe(format_fares(tbl_to_dest), use_container_width=True, hide_index=True)
    else:
        st.info("Select an Origin, Destination, and at least one Ticket Type in the sidebar.")

# --- 4. DATA TABLE VIEW ---
with st.expander("View Raw Fare Data"):
    if origin and destination and not df.empty:
        st.dataframe(
            df[(df["ORIGIN_CLEAN"] == origin) | (df["DEST_CLEAN"] == destination)],
            use_container_width=True,
        )
