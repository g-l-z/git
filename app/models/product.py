# -*- coding: utf-8 -*-
import json
import re
from collections import Counter
from datetime import datetime

from app.models.db import get_connection
from app.models.model_engine import ModelEngineRepository


class ProductRepository:
    @staticmethod
    def init_table():
        with get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS api_endpoints (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    path TEXT NOT NULL UNIQUE,
                    method TEXT NOT NULL DEFAULT 'GET',
                    owner TEXT DEFAULT '',
                    status INTEGER DEFAULT 1,
                    description TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS system_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT NOT NULL UNIQUE,
                    value TEXT,
                    label TEXT DEFAULT '',
                    group_name TEXT DEFAULT 'base',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            defaults = [
                ("system_name", "XHAgentOS \u667a\u80fd\u77ad\u671b\u4e0e\u95ee\u6570\u7cfb\u7edf", "\u7cfb\u7edf\u540d\u79f0", "base"),
                ("security_level", "standard", "\u5b89\u5168\u7b49\u7ea7", "security"),
                ("opinion_threshold", "70", "\u8206\u60c5\u9884\u8b66\u9608\u503c", "opinion"),
            ]
            for key, value, label, group_name in defaults:
                conn.execute("INSERT OR IGNORE INTO system_settings (key, value, label, group_name) VALUES (?, ?, ?, ?)", (key, value, label, group_name))
            endpoints = [
                ("\u4f1a\u8bdd\u53d1\u9001", "/admin/conversation/chat/{id}", "POST", "\u4f1a\u8bdd\u7ba1\u7406", "\u53d1\u9001\u7528\u6237\u6d88\u606f\u5e76\u89e6\u53d1\u6570\u5b57\u5458\u5de5\u56de\u590d"),
                ("\u6a21\u578b\u5bf9\u8bdd", "/admin/model/chat", "POST", "\u6a21\u578b\u5f15\u64ce", "\u7edf\u4e00\u6a21\u578b\u6d41\u5f0f\u5bf9\u8bdd\u63a5\u53e3"),
                ("\u77ad\u671b\u91c7\u96c6", "/admin/scout/crawl", "POST", "\u77ad\u671b\u7ba1\u7406", "\u6309\u6570\u636e\u6e90\u548c\u5173\u952e\u8bcd\u8fdb\u884c\u6df1\u5ea6\u91c7\u96c6"),
                ("\u95ee\u6570\u5206\u6790", "/admin/ask-data", "POST", "\u6570\u636e\u4ed3\u5e93", "\u9762\u5411\u6570\u636e\u4ed3\u5e93\u548c\u4f1a\u8bdd\u6570\u636e\u7684\u81ea\u7136\u8bed\u8a00\u95ee\u6570"),
                ("\u8206\u60c5\u5206\u6790", "/admin/opinion/api", "GET", "\u667a\u6167\u8206\u60c5", "\u805a\u5408\u804a\u5929\u548c\u77ad\u671b\u6570\u636e\u8f93\u51fa\u98ce\u9669\u5206\u6790"),
            ]
            for row in endpoints:
                conn.execute("INSERT OR IGNORE INTO api_endpoints (name, path, method, owner, description) VALUES (?, ?, ?, ?, ?)", row)

    @staticmethod
    def get_counts():
        with get_connection() as conn:
            def count(table):
                try:
                    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                except Exception:
                    return 0
            return {
                "users": count("users"),
                "roles": count("roles"),
                "functions": count("functions"),
                "engines": count("model_engines"),
                "scout_sources": count("scout_sources"),
                "warehouse": count("data_warehouse"),
                "employees": count("digital_employees"),
                "skills": count("digital_employee_skills"),
                "conversations": count("conversations"),
                "messages": count("messages"),
                "endpoints": count("api_endpoints"),
            }

    @staticmethod
    def get_recent_activity(limit=8):
        items = []
        with get_connection() as conn:
            try:
                rows = conn.execute("SELECT title, source_name, crawled_at FROM data_warehouse ORDER BY crawled_at DESC LIMIT ?", (limit,)).fetchall()
                for row in rows:
                    items.append({"type": "\u77ad\u671b", "title": row["title"], "source": row["source_name"], "time": row["crawled_at"]})
            except Exception:
                pass
            try:
                rows = conn.execute("SELECT content, created_at FROM messages ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
                for row in rows:
                    text = row["content"] or ""
                    items.append({"type": "\u4f1a\u8bdd", "title": text[:36], "source": "\u667a\u80fd\u804a\u5929", "time": row["created_at"]})
            except Exception:
                pass
        return sorted(items, key=lambda x: str(x.get("time") or ""), reverse=True)[:limit]

    @staticmethod
    def collect_texts(limit=300):
        texts = []
        with get_connection() as conn:
            try:
                rows = conn.execute("SELECT content FROM data_warehouse ORDER BY crawled_at DESC LIMIT ?", (limit,)).fetchall()
                for row in rows:
                    texts.append(str(row["content"] or ""))
            except Exception:
                pass
            try:
                rows = conn.execute("SELECT content FROM messages ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
                for row in rows:
                    texts.append(str(row["content"] or ""))
            except Exception:
                pass
        return texts

    @staticmethod
    def analyze_opinion():
        try:
            texts = ProductRepository.collect_texts(limit=300)
            all_text = " ".join(texts)
            chinese_pattern = re.compile(r"[\u4e00-\u9fff]{2,}")
            words = chinese_pattern.findall(all_text)
            word_counts = Counter(words)
            top_words = [{"name": w, "count": c} for w, c in word_counts.most_common(20)]
            total = sum(c for _, c in word_counts.most_common(200))
            if total > 0:
                score = min(100, int((len(set(w for w in all_text if "\u4e00" <= w <= "\u9fff")) / 2000) * 100))
                level = "\u9ad8" if score > 70 else "\u4e2d" if score > 40 else "\u4f4e"
            else:
                score = 0
                level = "\u4f4e"
            return {"score": score, "level": level, "sample_count": len(texts), "top_words": top_words, "summary": f"\u5f53\u524d\u6536\u96c6\u4e86{len(texts)}\u6761\u6570\u636e\u6837\u672c\uff0c\u5171\u8ba1{total}\u4e2a\u6709\u6548\u8bcd\u6c47\uff0c\u8206\u60c5\u98ce\u9669\u7b49\u7ea7\u4e3a{level}\u3002"}
        except Exception as e:
            return {"score": 0, "level": "\u4f4e", "sample_count": 0, "top_words": [], "summary": f"\u8206\u60c5\u5206\u6790\u5f02\u5e38: {e}"}

    @staticmethod
    def ask_data(question):
        counts = ProductRepository.get_counts()
        opinion = ProductRepository.analyze_opinion()
        question_lower = question.lower()
        if "\u7528\u6237" in question or "\u4eba\u6570" in question:
            answer = f"\u5f53\u524d\u5171\u6709 {counts['users']} \u4e2a\u6ce8\u518c\u7528\u6237\u3002"
        elif "\u4f1a\u8bdd" in question or "\u804a\u5929" in question:
            answer = f"\u5f53\u524d\u5171\u6709 {counts['conversations']} \u4e2a\u4f1a\u8bdd\uff0c\u5171 {counts['messages']} \u6761\u6d88\u606f\u3002"
        elif "\u5458\u5de5" in question or "\u6280\u80fd" in question:
            answer = f"\u7cfb\u7edf\u914d\u7f6e\u4e86 {counts['employees']} \u4e2a\u6570\u5b57\u5458\u5de5\uff0c{counts['skills']} \u9879\u6280\u80fd\u3002"
        elif "\u8206\u60c5" in question or "\u98ce\u9669" in question:
            answer = f"\u5f53\u524d\u8206\u60c5\u98ce\u9669\u7b49\u7ea7\u4e3a{opinion['level']}\uff0c\u8bc4\u5206 {opinion['score']}\uff0c\u6837\u672c\u6570 {opinion['sample_count']}\u3002"
        elif "\u6570\u636e" in question or "\u7edf\u8ba1" in question or "\u6982\u51b5" in question:
            answer = f"\u7cfb\u7edf\u8fd0\u884c\u6982\u51b5\uff1a\u7528\u6237 {counts['users']}\u3001\u4f1a\u8bdd {counts['conversations']}\u3001\u6d88\u606f {counts['messages']}\u3001\u6570\u5b57\u5458\u5de5 {counts['employees']}\u3001\u6280\u80fd {counts['skills']}\u9879\u3002"
        else:
            answer = f"\u7cfb\u7edf\u8fd0\u884c\u6982\u89c8\uff1a\u7528\u6237 {counts['users']}\u3001\u4f1a\u8bdd {counts['conversations']}\u3001\u6d88\u606f {counts['messages']}\u3001\u77ad\u671b\u5165\u5e93 {counts['warehouse']}\u3001\u63a5\u53e3 {counts['endpoints']}\u3002\u53ef\u7ee7\u7eed\u6309\u7528\u6237\u3001\u4f1a\u8bdd\u3001\u8206\u60c5\u3001\u91c7\u96c6\u7b49\u4e3b\u9898\u8ffd\u95ee\u3002"
        return {"answer": answer, "cards": counts, "opinion": opinion}

    @staticmethod
    def get_endpoints():
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM api_endpoints ORDER BY id DESC").fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def save_endpoint(data):
        with get_connection() as conn:
            eid = data.get("id")
            if eid:
                conn.execute("UPDATE api_endpoints SET name=?, path=?, method=?, owner=?, status=?, description=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (data["name"], data["path"], data["method"], data["owner"], int(data["status"]), data["description"], eid))
            else:
                conn.execute("INSERT INTO api_endpoints (name, path, method, owner, status, description) VALUES (?, ?, ?, ?, ?, ?)", (data["name"], data["path"], data["method"], data["owner"], int(data["status"]), data["description"]))
        return True

    @staticmethod
    def get_settings():
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM system_settings ORDER BY group_name, id").fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def save_setting(key, value):
        with get_connection() as conn:
            conn.execute("INSERT OR REPLACE INTO system_settings (key, value, label, group_name, updated_at) VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)", (key, value, key, "base"))
        return True

    @staticmethod
    def get_screen_data():
        """\u83b7\u53d6\u5927\u5c4f\u5c55\u793a\u6570\u636e"""
        counts = ProductRepository.get_counts()
        opinion = ProductRepository.analyze_opinion()
        messages_trend = []
        with get_connection() as conn:
            try:
                rows = conn.execute("SELECT DATE(created_at) as day, COUNT(*) as cnt FROM messages WHERE created_at >= DATE('now', '-7 days') GROUP BY DATE(created_at) ORDER BY day ASC").fetchall()
                for row in rows:
                    messages_trend.append({"day": row["day"], "count": row["cnt"]})
            except Exception:
                pass
        table_stats = [
            {"name": "\u7528\u6237", "value": counts["users"]},
            {"name": "\u4f1a\u8bdd", "value": counts["conversations"]},
            {"name": "\u6d88\u606f", "value": counts["messages"]},
            {"name": "\u6570\u5b57\u5458\u5de5", "value": counts["employees"]},
            {"name": "\u6570\u636e\u4ed3\u5e93", "value": counts["warehouse"]},
            {"name": "\u6a21\u578b\u5f15\u64ce", "value": counts["engines"]},
            {"name": "\u63a5\u53e3", "value": counts["endpoints"]},
        ]
        word_cloud = [{"name": w.get("name", ""), "value": w.get("count", 0)} for w in opinion.get("top_words", [])]
        return {"counts": counts, "messages_trend": messages_trend, "table_stats": table_stats, "word_cloud": word_cloud, "opinion": opinion}

    @staticmethod
    def conversation_export_payload(conversation_id):
        with get_connection() as conn:
            conversation = conn.execute("SELECT * FROM conversations WHERE id=?", (conversation_id,)).fetchone()
            messages = conn.execute("""
                SELECT m.*, CASE WHEN m.sender_type = 1 THEN u.username ELSE e.name END as sender_name
                FROM messages m
                LEFT JOIN users u ON m.sender_type = 1 AND m.sender_id = u.id
                LEFT JOIN digital_employees e ON m.sender_type = 2 AND m.sender_id = e.id
                WHERE m.conversation_id=?
                ORDER BY m.created_at ASC
            """, (conversation_id,)).fetchall()
        return dict(conversation) if conversation else None, [dict(row) for row in messages]
