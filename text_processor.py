import pandas as pd
import json
from typing import Dict


class TextProcessor:
    
    def __init__(
        self,
        stopwords_filepath: str,
        corpus_filepath: str,
        idx2label_filepath: str
        ) -> None:
        with open(stopwords_filepath, 'r', encoding='utf-8') as fileread:
            stopwords_init = fileread.read()
            stopwords_list = []
            for word in stopwords_init.split():
                word = word.strip().lower()
                if word: 
                    stopwords_list.append(word)
            self.stopwords = set(stopwords_list) 


        with open(idx2label_filepath, 'r', encoding='utf-8') as fileread:
            self.idx2label = json.load(fileread)
        
        self.corpus = pd.read_csv(corpus_filepath)
        
        self.corpus['label_name'] = self.corpus['label'].map({int(k): v for k, v in self.idx2label.items()})

        self.word_freq = {}

        alltexts = ' '.join(self.corpus['text'].astype(str))

        texts = alltexts.lower()
        punctuation = ".,!?;:\"'()[]{}@#$%^&*+=<>/\\|`~-_"
        for p in punctuation:
            texts = texts.replace(p, ' ')
        
        words = texts.split()

        for word in words:
            is_alpha = True
            for char in word:
                if not char.isalpha():
                    is_alpha = False
                    break
            if is_alpha and word not in self.stopwords and len(word) >= 2:
                if word in self.word_freq:
                    self.word_freq[word] += 1
                else:
                    self.word_freq[word] = 1

        self.word2idx = {}
        self.idx2word = {}
        self.save()

        
    def add_file(self, add_file_path: str) -> None:
        data = pd.read_csv(add_file_path)
        all_text = ' '.join(data['text'].astype(str))
        text = all_text.lower()
        punctuation = ".,!?;:\"'()[]{}@#$%^&*+=<>/\\|`~-_"
        for p in punctuation:
            text = text.replace(p, ' ')
        words = text.split()

        for word in words:
            is_alpha = True
            for char in word:
                if not char.isalpha():
                    is_alpha = False
                    break
            if is_alpha and word not in self.stopwords and len(word) >= 2:
                if word in self.word_freq:
                    self.word_freq[word] += 1
                else:
                    self.word_freq[word] = 1


        self.save()

    def delete_file(self, delete_file_path) -> None:
        delete_data = pd.read_csv(delete_file_path)
        all_text = ' '.join(delete_data['text'].astype(str))
        text = all_text.lower()
        punctuation = ".,!?;:\"'()[]{}@#$%^&*+=<>/\\|`~-_"
        for p in punctuation:
            text = text.replace(p, ' ')
        words = text.split()

        for word in words:
            is_alpha = True
            for char in word:
                if not char.isalpha():
                    is_alpha = False
                    break
            if is_alpha and word not in self.stopwords and len(word) >= 2:
                if word in self.word_freq:
                    self.word_freq[word] -= 1
                    if self.word_freq[word] <= 0:
                        del self.word_freq[word]


        self.save()

    def load(self) -> None:
        self.word_freq = {}
        self.word2idx = {}  
        self.idx2word = {}
        with open('word_freq.txt', 'r', encoding='utf-8') as fileread:
            for line in fileread:
                line = line.strip()
                if line:
                    parts = line.split('\t')
                    if len(parts) ==2:
                        word, freq = parts
                        self.word_freq[word] = int(freq)




    def save(self) -> None:
        with open('word_freq.txt', 'w', encoding='utf-8') as filewrite:
            word_freq_list = []
            for word, freq in self.word_freq.items():
                word_freq_list.append((word, freq))
            for i in range(len(word_freq_list)):
                for j in range(i + 1, len(word_freq_list)):
                    if word_freq_list[i][1] < word_freq_list[j][1]: 
                        word_freq_list[i], word_freq_list[j] = word_freq_list[j], word_freq_list[i]
                    elif word_freq_list[i][1] == word_freq_list[j][1]:
                        if word_freq_list[i][0] > word_freq_list[j][0]:
                            word_freq_list[i], word_freq_list[j] = word_freq_list[j], word_freq_list[i]
            for word, freq in word_freq_list:
                filewrite.write(f"{word}\t{freq}\n")
        self.word2idx = {}
        with open('word2idx.txt', 'w', encoding='utf-8') as filewrite:
            sorted_words = list(self.word_freq.keys())
            sorted_words.sort()
            for idx in range(len(sorted_words)):
                word = sorted_words[idx]
                self.word2idx[word] = idx
                filewrite.write(f'{word}\t{idx}\n')

        self.idx2word = {}
        with open('idx2word.txt', 'w', encoding='utf-8') as filewrite:
            sorted_words = list(self.word_freq.keys())
            sorted_words.sort()
            for idx in range(len(sorted_words)):
                word = sorted_words[idx]
                self.idx2word[idx] = word
                filewrite.write(f'{idx}\t{word}\n')



if __name__ == "__main__":
    
    tp = TextProcessor(
        stopwords_filepath="data/stop_words_english.txt",
        corpus_filepath="data/ag_news_test.csv",
        idx2label_filepath="data/idx2label.json",
    )