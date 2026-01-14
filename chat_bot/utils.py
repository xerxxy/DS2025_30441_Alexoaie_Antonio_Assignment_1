import os


def get_current_file_path():
    return os.path.dirname(os.path.abspath(__file__))


def compute_static_similarity_two_snippets(snippet1, snippet2):
    set1 = set(snippet1.split())
    set2 = set(snippet2.split())
    common_words = set1.intersection(set2)
    total_words = set1.union(set2)
    if not total_words:
        return 0.0
    similarity = len(common_words) / len(total_words)
    return similarity