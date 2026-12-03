"""Local presentation panel. Never opens serial ports or loads private MSSQL settings."""
import argparse
from pathlib import Path
import uvicorn
from backend.app import create_app

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8870)
    parser.add_argument('--database',type=Path,default=Path(__file__).resolve().parents[1]/'data/presentation.sqlite3')
    args=parser.parse_args()
    uvicorn.run(create_app(args.database),host='127.0.0.1',port=args.port)

if __name__=='__main__':main()
