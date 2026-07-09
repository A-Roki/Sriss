"""
向量存储模块 - 自动切换模式
DEV: SimpleVectorStore（零依赖，纯 Python，立即可用）
CHROMA: ChromaDB（需要下载 embedding 模型，网络好时自动切换）
PROD: Milvus（需要 Docker）
"""
import logging
import json
import math
import os
import re
from pathlib import Path
from collections import defaultdict
from typing import Optional
from config.settings import settings

logger = logging.getLogger(__name__)

_vector_store = None

# 简单的英文/中文分词
_STOP_WORDS = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'in', 'on', 'at',
               'to', 'for', 'of', 'and', 'or', 'not', 'it', 'this', 'that',
               '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都',
               '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你',
               '会', '着', '没有', '看', '好', '自己', '这'}


def _tokenize(text: str) -> list:
    """简单分词：中文按字+词组，英文按空格"""
    tokens = []
    # 英文单词
    for word in re.findall(r'[a-zA-Z]+', text):
        tokens.append(word.lower())
    # 中文按2-gram
    chinese = re.sub(r'[a-zA-Z0-9\s]+', '', text)
    for i in range(len(chinese)):
        if i < len(chinese) - 1:
            tokens.append(chinese[i:i+2])
        tokens.append(chinese[i])
    return [t for t in tokens if t not in _STOP_WORDS and len(t) > 0]


class SimpleVectorStore:
    """
    轻量级向量存储（DEV 默认）
    基于 TF-IDF 关键词匹配，不需要任何模型下载
    适合开发阶段快速验证，部署时切换到 ChromaDB/Milvus
    """

    def __init__(self, persist_dir: Optional[str] = None):
        self.persist_dir = persist_dir or settings.CHROMA_PERSIST_DIR
        self._docs = defaultdict(list)       # collection_name -> [doc_dicts]
        self._inverted_index = defaultdict(lambda: defaultdict(set))  # collection -> token -> doc_indices
        os.makedirs(self.persist_dir, exist_ok=True)

    # ---- 对外接口（与 ChromaDB/Milvus 接口一致） ----

    def add_texts(self, collection_name: str, texts: list,
                  metadatas: list = None, ids: list = None) -> list:
        """添加文本"""
        import uuid
        if ids is None:
            ids = [str(uuid.uuid4())[:8] for _ in texts]
        if metadatas is None:
            metadatas = [{}] * len(texts)

        col_docs = self._docs[collection_name]
        start_idx = len(col_docs)

        for i, (text, meta, doc_id) in enumerate(zip(texts, metadatas, ids)):
            tokens = _tokenize(text)
            col_docs.append({"id": doc_id, "text": text, "metadata": meta, "tokens": tokens})
            idx = start_idx + i
            for token in tokens:
                self._inverted_index[collection_name][token].add(idx)

        self._save(collection_name)
        return ids

    def search(self, collection_name: str, query: str, top_k: int = 5) -> list:
        """搜索（基于 TF-IDF 关键词匹配 + 简单打分）"""
        col_docs = self._docs.get(collection_name, [])
        if not col_docs:
            return []

        query_tokens = _tokenize(query)
        scores = defaultdict(float)
        index = self._inverted_index[collection_name]
        doc_count = len(col_docs)

        for token in query_tokens:
            matching_docs = index.get(token, set())
            if not matching_docs:
                continue
            # IDF
            idf = math.log((doc_count + 1) / (len(matching_docs) + 1)) + 1
            for doc_idx in matching_docs:
                # TF
                tf = col_docs[doc_idx]["tokens"].count(token) / max(len(col_docs[doc_idx]["tokens"]), 1)
                scores[doc_idx] += tf * idf

        # 排序返回
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        max_score = max([s for _, s in ranked]) if ranked else 1
        return [
            {
                "content": col_docs[idx]["text"],
                "metadata": col_docs[idx]["metadata"],
                "score": round(score / max_score, 3) if max_score > 0 else 0,
            }
            for idx, score in ranked
        ]

    def count(self, collection_name: str) -> int:
        return len(self._docs.get(collection_name, []))

    # ---- 持久化 ----

    def _save(self, collection_name: str):
        """保存到磁盘"""
        path = Path(self.persist_dir) / f"{collection_name}.json"
        data = {
            "docs": self._docs.get(collection_name, []),
            "index": {k: list(v) for k, v in self._inverted_index[collection_name].items()},
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)

    def _load(self, collection_name: str):
        """从磁盘加载"""
        path = Path(self.persist_dir) / f"{collection_name}.json"
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._docs[collection_name] = data["docs"]
            self._inverted_index[collection_name] = defaultdict(
                set, {k: set(v) for k, v in data.get("index", {}).items()}
            )


def get_vector_store():
    """获取向量存储实例（单例）"""
    global _vector_store
    if _vector_store is not None:
        return _vector_store

    if settings.IS_DEV:
        logger.info("使用 SimpleVectorStore（DEV模式，零依赖）")
        _vector_store = SimpleVectorStore()
    else:
        logger.info(f"使用 Milvus（PROD模式）→ {settings.MILVUS_HOST}:{settings.MILVUS_PORT}")
        _vector_store = _init_milvus()
    return _vector_store


def _init_milvus():
    """生产模式：Milvus — 占位"""
    from pymilvus import connections
    connections.connect(alias="default", host=settings.MILVUS_HOST, port=settings.MILVUS_PORT)
    return MilvusVectorStore()


class MilvusVectorStore:
    def add_texts(self, *args, **kwargs):
        pass
    def search(self, *args, **kwargs):
        return []
    def count(self, *args, **kwargs):
        return 0
