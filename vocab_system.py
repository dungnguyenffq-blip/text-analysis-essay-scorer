from typing import Optional
import os
from text_processor import TextProcessor


class Role:
    def __init__(self, user_name: str, access: str, name: str):
        
        self.user_name = user_name
        self.access = access
        self.name = name
    
    def get_user_name(self):
        return self.user_name
    
    def get_access(self):
        return self.access

    def get_name(self):
        return self.name


class RoleBasedVocabSys:
    
    def __init__(
        self,
        users_info,
        stopwords_filepath = 'data/stop_words_english.txt',
        corpus_filepath = 'data/ag_news_test.csv',
        idx2label_filepath = 'data/idx2label.json'
        ):
        
        
        # replace with correct initialization
        self.users_info = users_info
        self.current_user = None
        self.text_processor = None
        self.stopwords_filepath = stopwords_filepath
        self.corpus_filepath = corpus_filepath
        self.idx2label_filepath = idx2label_filepath

    def _init_text_processor(self):
            if self.text_processor is None:
                self.text_processor = TextProcessor(
                    self.stopwords_filepath, 
                    self.corpus_filepath, 
                    self.idx2label_filepath
            )
        
        
    def start(self):
        
        print('Welcome to the Mark system v0.0!')
        while True:
            if self.current_user is None:
                print('Please Login:')
                print('1.Exit')
                print('2.Login')
                choice = self.get_user_choice()
                if choice == '1':
                    break
                elif choice == '2':
                    self.login()
            else:
                menu = self.generate_menu()
                print(menu)
                choice = self.get_user_choice()
                if choice == '1':
                    break
                elif choice == '2':
                    self.current_user = None
                    print('Please login:')
                elif choice == '3':
                    self.show_top_10_freq_vocab()
                elif choice == '4':
                    self.show_last_10_freq_vocab()
                elif choice == '5' and self.current_user.get_access() == "admin":
                    self.update_vocab_for_adding()
                elif choice == '6' and self.current_user.get_access() == "admin":
                    self.update_vocab_for_excluding()

    def generate_menu(self) -> str:
        
        menu = "Please choose one option below:\n1.Exit\n2.Logout/Re-Login\n3.Show top 10 frequency vocabularies\n4.Show last 10 frequency vocabularies"
        if self.current_user and self.current_user.get_access() == "admin":
            menu += '\n5.Updating Vobulary for adding\n6.Updating Vobulary for excluding' 
        return menu

    def verify_user_choice(self, user_choice) -> bool:
        # YOUR CODES START HERE
        if self.current_user is None:
            return user_choice in ['1','2']
        else: 
            valid_choice = ['1','2','3','4']
            if self.current_user.get_access() == 'admin':
                valid_choice += ['5','6']
            return user_choice in  valid_choice
    
    def get_user_choice(self):
  
        while True:
            choice = input('Enter your choice:').strip()
            if self.verify_user_choice(choice):
                return choice

    
    def login(self):

        username = input('Please key your account name:').strip()
        password = input('Please key your password:').strip()
        actual_username = None
        lowercase_users = {k.lower(): k for k in self.users_info.keys()}
        actual_username = lowercase_users.get(username.lower())
    
        if actual_username and password == self.users_info[actual_username]['password']:
            user_data = self.users_info[actual_username]
            self.current_user = Role(user_name=actual_username, access=user_data['role'], name=user_data['name'])
            print(f'Welcome {self.current_user.get_name()}')
            return True
        else:
            print('Username not found. Please try again.')
            return False
    def show_top_10_freq_vocab(self):
        self._init_text_processor()
        word_freq_items = list(self.text_processor.word_freq.items())
        word_freq_items.sort(key=lambda x: (-x[1], x[0]))
        print('\ntop 10 frequency vocabularies')
        for idx, (word, freq) in enumerate(word_freq_items[:10]):
            print(f"{idx+1}. {word}: {freq}")
        print()
    
    def show_last_10_freq_vocab(self):
        self._init_text_processor()
        word_freq_items = list(self.text_processor.word_freq.items())
        word_freq_items.sort(key=lambda x: (x[1], x[0]))
        print('\nlast 10 frequency vocabularies')
        for idx, (word, freq) in enumerate(word_freq_items[:10]):
            print(f"{idx+1}. {word}: {freq}")
        print()

    def update_vocab_for_adding(self):
        self._init_text_processor()
        add_file_path = 'data/a1dd.csv'
        if os.path.exists(add_file_path):
            self.text_processor.add_file(add_file_path)
            print(f"Vocabulary updated by adding words from {add_file_path}")
    
    def update_vocab_for_excluding(self):
        self._init_text_processor()
        delete_file_path = 'data/delete.csv'
        if os.path.exists(delete_file_path):
            self.text_processor.delete_file(delete_file_path)
            print(f"Vocabulary updated by excluding words from {delete_file_path}")


if __name__ == "__main__":
    users_info = {
        "Jueqing": {
            "role": "reader",
            "password": "jueqing123",
            "name": "Jueqing Lu"
        },
        "Trang": {
            "role": "admin",
            "password": "trang123",
            "name": "Trang Vu"
        },
        "land": {
            "role": "admin",
            "password": "landu123",
            "name": "Lan Du"
        }
        
    }
    a_sys = RoleBasedVocabSys(users_info)
    a_sys.start()
    