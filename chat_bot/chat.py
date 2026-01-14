import json
from utils import get_current_file_path, compute_static_similarity_two_snippets

class StaticResponseChatBot:
    def __init__(self):
        dir_path = get_current_file_path()
        responses_path = dir_path + '/responses.json'
        self.responses_dict = json.load(open(dir_path, 'r'))
        
    def get_static_response(self, user_input):
        max_similarity = 0.0
        for _, text in self.responses_dict.items():
            similarity = compute_static_similarity_two_snippets(user_input, text)
            if similarity > max_similarity:
                max_similarity = similarity
        return max_similarity



class LLMApiChatBot:
    def __init__(self, llm_api):
        self.llm_api = llm_api
        
    def get_llm_response(self, user_input):
        response = self.llm_api.generate_response(user_input)
        return response



