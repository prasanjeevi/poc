```
mkdir poc
cd poc
uv venv --python 3.11
source .venv/bin/activate

uv init --vcs none --bare
uv add streamlit
pip install -r requirements.txt
pip install streamlit

streamlit run app.py

Local URL: http://localhost:8501
Network URL: http://192.168.0.111:8501

https://www.sqlite.org/download.html
sqlite --version
sqlite3 inventory.db
sqlite> .tables

ALTER TABLE products
ADD COLUMN gst REAL DEFAULT 0.0;
.exit
```