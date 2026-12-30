from src.gmail_reader import list_recent_subjects

for subject in list_recent_subjects(5):
    print("-", subject)