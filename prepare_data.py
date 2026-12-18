"""Menyiapkan dataset NSL-KDD menjadi Train_data.csv dan test_data.csv.

Format kolom dibuat sama dengan dataset Kaggle yang dipakai notebook referensi:
41 fitur + kolom target `xAttack` (normal / dos / probe / r2l / u2r).

Sumber: NSL-KDD (Tavallaee et al., 2009) lewat mirror GitHub defcom17/NSL_KDD.
Data uji berisi 10.000 sampel acak dari KDDTest+ (seed 42), sama seperti
ukuran data uji pada notebook referensi (10.000 baris).
"""
import os
import urllib.request
import pandas as pd

BASE = "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/"
DATA_DIR = "data"
SEED = 42

COLUMNS = [
    "duration", "protocol_type", "service", "flag", "src_bytes", "dst_bytes",
    "land", "wrong_fragment", "urgent", "hot", "num_failed_logins", "logged_in",
    "num_compromised", "root_shell", "su_attempted", "num_root",
    "num_file_creations", "num_shells", "num_access_files", "num_outbound_cmds",
    "is_host_login", "is_guest_login", "count", "srv_count", "serror_rate",
    "srv_serror_rate", "rerror_rate", "srv_rerror_rate", "same_srv_rate",
    "diff_srv_rate", "srv_diff_host_rate", "dst_host_count",
    "dst_host_srv_count", "dst_host_same_srv_rate", "dst_host_diff_srv_rate",
    "dst_host_same_src_port_rate", "dst_host_srv_diff_host_rate",
    "dst_host_serror_rate", "dst_host_srv_serror_rate", "dst_host_rerror_rate",
    "dst_host_srv_rerror_rate", "label", "difficulty",
]

ATTACK_GROUPS = {
    "dos": ["back", "land", "neptune", "pod", "smurf", "teardrop", "apache2",
            "udpstorm", "processtable", "worm", "mailbomb"],
    "probe": ["satan", "ipsweep", "nmap", "portsweep", "mscan", "saint"],
    "r2l": ["guess_passwd", "ftp_write", "imap", "phf", "multihop",
            "warezmaster", "warezclient", "spy", "xlock", "xsnoop",
            "snmpguess", "snmpgetattack", "httptunnel", "sendmail", "named"],
    "u2r": ["buffer_overflow", "loadmodule", "rootkit", "perl", "sqlattack",
            "xterm", "ps"],
}
LABEL_TO_GROUP = {a: g for g, lst in ATTACK_GROUPS.items() for a in lst}
LABEL_TO_GROUP["normal"] = "normal"


def _load(name):
    path = os.path.join(DATA_DIR, name)
    if not os.path.exists(path):
        os.makedirs(DATA_DIR, exist_ok=True)
        print(f"Mengunduh {name} ...")
        urllib.request.urlretrieve(BASE + name, path)
    df = pd.read_csv(path, names=COLUMNS)
    unknown = set(df["label"]) - set(LABEL_TO_GROUP)
    assert not unknown, f"Label belum dipetakan: {unknown}"
    df["xAttack"] = df["label"].map(LABEL_TO_GROUP)
    return df.drop(columns=["label", "difficulty"])


def main():
    train = _load("KDDTrain+.txt")
    test = _load("KDDTest+.txt").sample(n=10000, random_state=SEED).reset_index(drop=True)
    train.to_csv(os.path.join(DATA_DIR, "Train_data.csv"), index=False)
    test.to_csv(os.path.join(DATA_DIR, "test_data.csv"), index=False)
    print("Train:", train.shape, "| Test:", test.shape)
    print(train["xAttack"].value_counts().to_dict())
    print(test["xAttack"].value_counts().to_dict())


if __name__ == "__main__":
    main()
