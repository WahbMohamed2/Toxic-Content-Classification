import pandas as pd
import os
from datetime import datetime


class ToxicityDatabase:
    def __init__(self, csv_path="toxicity_records.csv", uploads_dir="uploaded_images"):
        """Initialize CSV-based database."""
        self.csv_path = csv_path
        self.uploads_dir = uploads_dir
        self.columns = [
            "timestamp",
            "input_type",
            "text",
            "label",
            "confidence",
            "non_toxic_score",
            "toxic_score",
            "image_filename",  # New column for storing image file path
        ]

        # Create uploads directory if it doesn't exist
        if not os.path.exists(self.uploads_dir):
            os.makedirs(self.uploads_dir)

        # Create CSV if it doesn't exist
        if not os.path.exists(self.csv_path):
            df = pd.DataFrame(columns=self.columns)
            df.to_csv(self.csv_path, index=False)
        else:
            # Add image_filename column if it doesn't exist (for backwards compatibility)
            df = pd.read_csv(self.csv_path)
            if "image_filename" not in df.columns:
                df["image_filename"] = ""
                df.to_csv(self.csv_path, index=False)

    def add_record(
        self, text, classification_result, input_type="text", image_filename=None
    ):
        """
        Add a new classification record to the database.

        Args:
            text: Input text or image caption
            classification_result: Dict with classification outputs
            input_type: "text" or "image"
            image_filename: Path to saved image file (optional)
        """
        # Read existing data
        df = pd.read_csv(self.csv_path)

        # Create new record
        new_record = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "input_type": input_type,
            "text": text,
            "label": classification_result["label"],
            "confidence": classification_result["confidence"],
            "non_toxic_score": classification_result["non_toxic_score"],
            "toxic_score": classification_result["toxic_score"],
            "image_filename": image_filename if image_filename else "",
        }

        # Append and save
        df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
        df.to_csv(self.csv_path, index=False)

    def get_all_records(self):
        """
        Retrieve all records from the database.

        Returns:
            pd.DataFrame: All records
        """
        return pd.read_csv(self.csv_path)

    def get_stats(self):
        """
        Get database statistics.

        Returns:
            dict: Statistics about stored records
        """
        df = pd.read_csv(self.csv_path)

        if len(df) == 0:
            return {
                "total_records": 0,
                "text_inputs": 0,
                "image_inputs": 0,
                "toxic_count": 0,
                "non_toxic_count": 0,
            }

        stats = {
            "total_records": len(df),
            "text_inputs": len(df[df["input_type"] == "text"]),
            "image_inputs": len(df[df["input_type"] == "image"]),
            "toxic_count": len(df[df["label"] == "toxic"]),
            "non_toxic_count": len(df[df["label"] == "non-toxic"]),
        }

        return stats
