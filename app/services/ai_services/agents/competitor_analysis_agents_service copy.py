
from app.services.ai_services import ContentState
import pandas as pd
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

model = SentenceTransformer("all-MiniLM-L6-v2")

class CompetitorAnalysisAgents:
    @staticmethod
    def clean_text(text):
        return str(text).lower().strip()

    @staticmethod
    def load_data():
        my_df = pd.read_excel('/home/ghost/ghost-ai-agent/1324_ItemData_260696038_1_20250506_164029.xlsx')
        comp_df = pd.read_excel('/home/ghost/ghost-ai-agent/Valves -_ Ball Valves.xlsx')
        my_df['clean_desc'] = my_df['Invoice Description'].fillna("").apply(CompetitorAnalysisAgents.clean_text)
        comp_df['clean_desc'] = comp_df['Box-sc-1z9git-0 3'].fillna("").apply(CompetitorAnalysisAgents.clean_text)
        return my_df, comp_df

    @staticmethod
    def encode_descriptions(descriptions, batch_size=256):
        all_embeddings = []
        for i in tqdm(range(0, len(descriptions), batch_size), desc="Encoding descriptions"):
            batch = descriptions[i:i + batch_size]
            embeddings = model.encode(batch, convert_to_numpy=True, normalize_embeddings=True)
            all_embeddings.append(embeddings)
        return np.vstack(all_embeddings).astype('float32')

    @staticmethod
    def match_products(my_df, comp_df, threshold=0.75):
        my_embeddings = CompetitorAnalysisAgents.encode_descriptions(my_df['clean_desc'].tolist())
        comp_embeddings = CompetitorAnalysisAgents.encode_descriptions(comp_df['clean_desc'].tolist())

        index = faiss.IndexFlatIP(comp_embeddings.shape[1])
        index.add(comp_embeddings)

        batch_size = 256
        results = []

        for i in tqdm(range(0, len(my_embeddings), batch_size), desc="Matching batches"):
            query_batch = my_embeddings[i:i + batch_size]
            scores, indices = index.search(query_batch, 1)

            for j, (score, idx) in enumerate(zip(scores, indices)):
                if score[0] >= threshold:
                    row = i + j
                    results.append({
                        'my_product': my_df.iloc[row]['Invoice Description'],
                        'my_price': my_df.iloc[row]['US Price List Price Amount'],
                        'competitor_product': comp_df.iloc[idx[0]]['Box-sc-1z9git-0 3'],
                        'competitor_price': comp_df.iloc[idx[0]]['ProductPriceText__ProductPriceTextAmount-sc-1r9ap75-0'],
                        'similarity': float(score[0])
                    })
        return pd.DataFrame(results)

    @staticmethod
    def productAnalysis(state: ContentState) -> ContentState:
        my_df, comp_df = CompetitorAnalysisAgents.load_data()
        match_df = CompetitorAnalysisAgents.match_products(my_df, comp_df)
        match_df.to_excel("product_price_comparison_fast.xlsx", index=False)
        print("✅ Matching completed. Results saved.")
        return state

