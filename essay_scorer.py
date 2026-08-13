from text_processor import TextProcessor
import math

class EssayScorer:
    
    def __init__(self, text_processor):
        self.tp = text_processor
        self.punctuation = ".,!?;:\"'()[]{}@#$%^&*+=<>/\\|`~-_"
    
    def as_float(self, x):
        return 0.0 if x is None else float(x)

    def words_split(self, text:str):
        text_clean = text.lower()
        for mark in self.punctuation:
            text_clean = text_clean.replace(mark, " ")
            
        words_list = text_clean.split()
            
        all_words = []
        content_words = []
        content_set = set()

        for w in words_list:
            if len(w) < 2:
                continue
            is_alpha = True
            for ch in w:
                if not ch.isalpha():
                    is_alpha = False
                    break
            if not is_alpha:
                continue

            all_words.append(w)
            if w not in self.tp.stopwords:
                content_words.append(w)
                if w not in content_set:
                    content_set.add(w)

        return all_words, content_words, content_set
    
    def score_length(self, word_count: int) -> float:
        if 300 <= word_count <= 500:
            return 10.0
        diff = 300 - word_count if word_count < 300 else word_count - 500
        steps = (diff + 19) // 20
        score = 10.0 - steps * 1.0
        return 0.0 if score < 0.0 else score

    def score_relevance(self, topic_words, essay_content_words) -> float:
        if not topic_words:
            return 0.0
        counts = {}
        for w in essay_content_words:
            counts[w] = counts.get(w, 0) + 1
        cap_total= len(topic_words) * 3
        hits = 0
        for w in topic_words:
            c = counts.get(w, 0)
            if c > 3:
                c = 3 
            hits += c
        return 40.0 * hits / cap_total
        

    def score_rarity(self, content_set) -> float:
        uniq_cnt = len(content_set)
        if uniq_cnt == 0:
            return 0.0
        total_points = 0.0
        for w in content_set:
            freq = self.tp.word_freq.get(w, None)
            if freq is None or freq == 0:
                pts = -1
            elif 1 <= freq <= 3:
                pts = 5
            elif 4 <= freq <= 20:
                pts = 4
            elif 21 <= freq <= 50:
                pts = 3
            elif 51 <= freq <= 100:
                pts = 2
            else:
                pts = 1
            total_points += pts

        score = 30.0 * total_points / (3.0 * uniq_cnt)
        if score > 30.0:
            score = 30.0
        if score < 0.0:
            score = 0.0
        return score

    def score_variety(self, content_words, content_set) -> float:
        L = len(content_words)
        if L == 0:
            return 0.0
        U = len(content_set)
        return 20.0 * math.sqrt(U / L)
    
    def filler_penalty(self, all_words, content_words) -> float:
        total = len(all_words)
        if total == 0:
            return 0.0
        stop_cnt = total - len(content_words)
        return -10.0 if stop_cnt * 2 >= total else 0.0

    def score_essay(self, prob_statement: str, file_path:str):
        with open(file_path, "r") as fileread:
            essay_text = fileread.read()
        
        all_words, content_words, content_set = self.words_split(essay_text)
        self.last_all_words = all_words
        
        _, _, topic_content_set = self.words_split(prob_statement)
        topic_words = list(topic_content_set)

        length = self.as_float(self.score_length(len(all_words)))
        relevance = self.as_float(self.score_relevance(topic_words, content_words))
        rarity = self.as_float(self.score_rarity(content_set))
        variety = self.as_float(self.score_variety(content_words, content_set))
        penalty = self.as_float(self.filler_penalty(all_words, content_words))

        total = length + relevance + rarity + variety + penalty

        if total < 0.0:
            total = 0.0

        return {
            "length": round(length, 2),
            "relevance": round(relevance, 2),
            "rarity": round(rarity, 2),
            "variety": round(variety, 2),
            "penalty": round(penalty, 2),
            "total_score": round(total, 2),
            }

if __name__ == "__main__":
    tp = TextProcessor(
        stopwords_filepath="data/stop_words_english.txt",
        corpus_filepath="data/ag_news_test.csv",
        idx2label_filepath="data/idx2label.json",
    )
    scorer = EssayScorer(tp)
    prob_statement = "The impact of technology on education."
    score = scorer.score_essay(prob_statement, "sample_essay.txt")
    print(score)