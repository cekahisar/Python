
import os

def get_db_conn_poli() -> str:
    db_user = os.environ.get("POLI_USER", "")
    db_pass = os.environ.get("POLI_PASS", "")
    db_host = os.environ.get("POLI_HOST", "")
    db_port = os.environ.get("POLI_PORT", "3306")
    db_name = os.environ.get("POLI_DB", "")

    return f"mysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"



def get_db_conn_f9() ->  str:

    # Windows sistem değişkenlerinden verileri çekiyoruz.
    db_user = os.environ.get("F9_USER")
    db_pass = os.environ.get("F9_PASS")
    db_host = os.environ.get("F9_HOST")
    db_port = "5432"
    db_name = os.environ.get("F9_DB")

    conn = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"

    return conn

def get_db_conn_local() -> str:

    return "postgresql://postgres:test13232@localhost:5432/postgres"
    # return "postgresql+psycopg2://postgres:102030QQ@localhost:5432/postgres"


    




# if __name__ == "__main__":
#     print(get_db_conn_f9())
# print(get_db_conn_poli())
