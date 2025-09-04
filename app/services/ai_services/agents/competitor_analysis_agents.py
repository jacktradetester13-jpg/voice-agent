import pandas as pd
import numpy as np
import re
import faiss
from tqdm import tqdm
from sentence_transformers import SentenceTransformer, util
from joblib import Parallel, delayed
from nltk.corpus import wordnet
from keybert import KeyBERT
from app.services.ai_services import ContentState

model = SentenceTransformer("all-MiniLM-L6-v2")
kw_model = KeyBERT(model)

class CompetitorAnalysisAgents:
    @staticmethod
    def clean_text(text):
        return re.sub(r'[^a-zA-Z0-9\s]', '', str(text).lower().strip())

    @staticmethod
    def extract_keywords(text, top_n=5):
        keywords = kw_model.extract_keywords(text, stop_words='english', top_n=top_n)
        return [kw for kw, _ in keywords]

    @staticmethod
    def expand_with_synonyms(tokens):
        expanded = set(tokens)
        for token in tokens:
            for syn in wordnet.synsets(token):
                for lemma in syn.lemmas():
                    if "_" not in lemma.name():
                        expanded.add(lemma.name().lower())
        return expanded

    @staticmethod
    def load_data():
        my_df = pd.read_excel('/home/ghost/ghost-ai-agent/1324_ItemData_260696038_1_20250506_164029.xlsx')
        comp_df = pd.read_excel('/home/ghost/ghost-ai-agent/Valves -_ Ball Valves.xlsx')

        tqdm.pandas(desc="Cleaning My Data")
        my_df['clean_desc'] = my_df['Invoice Description'].fillna("").progress_apply(CompetitorAnalysisAgents.clean_text)
        my_df['tokens'] = my_df['clean_desc'].progress_apply(CompetitorAnalysisAgents.extract_keywords)
        my_df['tokens'] = my_df['tokens'].progress_apply(CompetitorAnalysisAgents.expand_with_synonyms)

        tqdm.pandas(desc="Cleaning Competitor Data")
        comp_df['clean_desc'] = comp_df['Box-sc-1z9git-0 3'].fillna("").progress_apply(CompetitorAnalysisAgents.clean_text)
        comp_df['tokens'] = comp_df['clean_desc'].progress_apply(CompetitorAnalysisAgents.extract_keywords)
        comp_df['tokens'] = comp_df['tokens'].progress_apply(CompetitorAnalysisAgents.expand_with_synonyms)

        return my_df, comp_df

    @staticmethod
    def encode_descriptions(descriptions, batch_size=256):
        all_embeddings = []
        for i in tqdm(range(0, len(descriptions), batch_size), desc="Encoding Descriptions"):
            batch = descriptions[i:i + batch_size]
            # normalize_embeddings=True: Ensures each resulting vector has unit length (L2 norm = 1). This is useful for tasks like similarity comparison using cosine similarity
            embeddings = model.encode(batch, convert_to_numpy=True, normalize_embeddings=True)
            all_embeddings.append(embeddings)
        return np.vstack(all_embeddings).astype('float32')

    @staticmethod
    def match_single_product(i, my_embedding, my_tokens, my_df, comp_embeddings, comp_df, threshold=0.6):
        index = faiss.IndexFlatIP(comp_embeddings.shape[1])
        index.add(comp_embeddings)
        scores, indices = index.search(my_embedding.reshape(1, -1), 1)
        score, idx = scores[0][0], indices[0][0]

        if score >= threshold:
            comp_tokens = comp_df.iloc[idx]['tokens']
            overlap = my_tokens & comp_tokens
            if len(overlap) >= 3:
                return {
                    'my_product': my_df.iloc[i]['Invoice Description'],
                    'my_price': my_df.iloc[i]['US Price List Price Amount'],
                    'competitor_product': comp_df.iloc[idx]['Box-sc-1z9git-0 3'],
                    'competitor_price': comp_df.iloc[idx]['ProductPriceText__ProductPriceTextAmount-sc-1r9ap75-0'],
                    'similarity': float(score),
                    'token_overlap': list(overlap)
                }
        return None


    @staticmethod
    def match_products(my_df, comp_df, threshold=0.6, n_jobs=4):
        my_embeddings = CompetitorAnalysisAgents.encode_descriptions(my_df['clean_desc'].tolist())
        comp_embeddings = CompetitorAnalysisAgents.encode_descriptions(comp_df['clean_desc'].tolist())

        results = Parallel(n_jobs=n_jobs)(
            delayed(CompetitorAnalysisAgents.match_single_product)(
                i, my_embeddings[i], set(my_df.iloc[i]['tokens']), my_df, comp_embeddings, comp_df, threshold
            ) for i in tqdm(range(len(my_df)), desc="Parallel Matching")
        )

        return pd.DataFrame([res for res in results if res])

    @staticmethod
    def productAnalysis(state: ContentState) -> ContentState:
        my_df, comp_df = CompetitorAnalysisAgents.load_data()
        match_df = CompetitorAnalysisAgents.match_products(my_df, comp_df)
        match_df.to_excel("enhanced_product_price_comparison.xlsx", index=False)
        print(f"✅ Matching completed with {len(match_df)} high-quality results.")
        state["visited_agents"] = "competitor_analysis_agent"
        return state
