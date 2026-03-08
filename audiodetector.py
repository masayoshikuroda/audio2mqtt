import numpy as np
from typing import List

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python.components import containers
from mediapipe.tasks.python.components.containers import Category
from mediapipe.tasks.python import audio
from mediapipe.tasks.python.audio import AudioClassifierResult

class AudioDetector:
    def __init__(self, model_file: str):
        base_options = python.BaseOptions(model_asset_path=model_file)
        options = audio.AudioClassifierOptions(base_options=base_options, max_results=4)
        self.classifier = audio.AudioClassifier.create_from_options(options)

    def detect(self, audio_data: np.ndarray, sample_rate: int):
        audio_clip = containers.AudioData.create_from_array(audio_data, sample_rate)
        classification_result_list = self.classifier.classify(audio_clip)
        #top_category = classification_result_list[0].classifications[0].categories[0]
        top_category = self.average(classification_result_list)[0]
        name = top_category.category_name
        score = top_category.score
        return name, score
    
    def average(self, classification_result_list: List[AudioClassifierResult]):
        sum_categories = {}

        for classification_result in classification_result_list:
            classification = classification_result.classifications[0]
            for category in classification.categories:
                category_name = category.category_name
                score = category.score
                if  category_name in sum_categories:
                    sum_categories[category_name] = score  + sum_categories[category_name] 
                else:
                    sum_categories[category_name] = score
                    
        ave_categories = {}
        for category_name in sum_categories.keys():
            ave_categories[category_name] = sum_categories[category_name] /  len(classification_result_list)
        #print(len(classification_result_list))
        #print(ave_categories)
        categories = []
        for category_name in ave_categories.keys():
            category = Category(category_name=category_name, score = ave_categories[category_name])
            categories.append(category)

        return sorted(categories, key=lambda c: c.score, reverse=True)          

