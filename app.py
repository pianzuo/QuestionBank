from __future__ import annotations

import json
import sqlite3
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "0.0.0.0"
PORT = 8000
DB_PATH = Path("./data/question_bank.db")
INDEX_PATH = Path("index.html")

TABLE_SCHEMAS = {
    "choice_questions": """
        CREATE TABLE IF NOT EXISTS choice_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER,
            source TEXT,
            knowledge_point TEXT,
            difficulty TEXT,
            stem TEXT,
            option_a TEXT,
            option_b TEXT,
            option_c TEXT,
            option_d TEXT,
            answer TEXT,
            analysis TEXT
        )
    """,
    "blank_questions": """
        CREATE TABLE IF NOT EXISTS blank_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER,
            source TEXT,
            knowledge_point TEXT,
            difficulty TEXT,
            stem TEXT,
            answer TEXT,
            analysis TEXT
        )
    """,
    "judgment_questions": """
        CREATE TABLE IF NOT EXISTS judgment_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER,
            source TEXT,
            knowledge_point TEXT,
            difficulty TEXT,
            stem TEXT,
            answer TEXT,
            analysis TEXT
        )
    """,
    "short_answer_questions": """
        CREATE TABLE IF NOT EXISTS short_answer_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER,
            source TEXT,
            knowledge_point TEXT,
            difficulty TEXT,
            stem TEXT,
            answer TEXT,
            analysis TEXT
        )
    """,
    "calculation_questions": """
        CREATE TABLE IF NOT EXISTS calculation_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER,
            source TEXT,
            knowledge_point TEXT,
            difficulty TEXT,
            stem TEXT,
            answer TEXT,
            analysis TEXT
        )
    """,
    "proof_questions": """
        CREATE TABLE IF NOT EXISTS proof_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER,
            source TEXT,
            knowledge_point TEXT,
            difficulty TEXT,
            stem TEXT,
            answer TEXT,
            analysis TEXT
        )
    """,
}


def initialize_database() -> dict[str, object]:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db_exists_before = DB_PATH.exists()

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        for sql in TABLE_SCHEMAS.values():
            cursor.execute(sql)
        conn.commit()

    return {
        "db_path": str(DB_PATH),
        "created": not db_exists_before,
        "tables": list(TABLE_SCHEMAS.keys()),
    }


class AppHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict[str, object], status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_index(self) -> None:
        if not INDEX_PATH.exists():
            self.send_error(HTTPStatus.NOT_FOUND, "index.html not found")
            return

        content = INDEX_PATH.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:  # noqa: N802
        if self.path in {"/", "/index.html"}:
            self._send_index()
            return

        if self.path == "/api/health":
            self._send_json({"ok": True})
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not Found")

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/api/init-db":
            self.send_error(HTTPStatus.NOT_FOUND, "Not Found")
            return

        try:
            result = initialize_database()
            self._send_json({"ok": True, **result})
        except sqlite3.Error as exc:
            self._send_json(
                {
                    "ok": False,
                    "error": f"SQLite 错误: {exc}",
                    "db_path": str(DB_PATH),
                },
                status=HTTPStatus.INTERNAL_SERVER_ERROR,
            )


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), AppHandler)
    print(f"Server running at http://{HOST}:{PORT}")
    server.serve_forever()
