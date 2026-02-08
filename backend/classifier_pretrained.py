import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch.nn.functional as F


class ToxicityClassifier:
    def __init__(self):
        """Initialize with a pre-trained toxicity classifier (no auth needed)."""
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        print(f"Loading toxicity classifier on {self.device}...")

        # Load toxic-bert model and tokenizer directly
        model_name = "unitary/toxic-bert"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name).to(
            self.device
        )
        self.model.eval()

        # toxic-bert predicts 6 labels: toxic, severe_toxic, obscene, threat, insult, identity_hate
        self.labels = [
            "toxic",
            "severe_toxic",
            "obscene",
            "threat",
            "insult",
            "identity_hate",
        ]

        print("✓ Loaded toxicity classifier")

    def classify(self, text):
        """
        Classify text for toxicity.

        Args:
            text: Input text string

        Returns:
            dict: Classification results
        """
        if not text or not text.strip():
            return {
                "label": "non-toxic",
                "confidence": 0.0,
                "non_toxic_score": 1.0,
                "toxic_score": 0.0,
            }

        # Tokenize and get predictions
        inputs = self.tokenizer(
            text, return_tensors="pt", truncation=True, max_length=512
        ).to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)
            # Apply sigmoid to get probabilities for multi-label classification
            probabilities = torch.sigmoid(outputs.logits)[0].cpu().numpy()

        # toxic-bert is multi-label, so we take the max probability across all toxic categories
        # or the first label which is 'toxic' as the main toxicity indicator
        toxic_score = float(probabilities[0])  # First label is 'toxic'

        # You can also take the max of all categories for more sensitivity:
        # toxic_score = float(max(probabilities))

        non_toxic_score = 1.0 - toxic_score

        # Determine label based on threshold
        if toxic_score > 0.5:
            label = "toxic"
            confidence = toxic_score
        else:
            label = "non-toxic"
            confidence = non_toxic_score

        result = {
            "label": label,
            "confidence": confidence,
            "non_toxic_score": non_toxic_score,
            "toxic_score": toxic_score,
        }

        return result
