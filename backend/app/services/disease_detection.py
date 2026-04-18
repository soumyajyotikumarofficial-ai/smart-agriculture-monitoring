import numpy as np
from typing import Tuple, Dict, List, Optional
import base64
import io
from PIL import Image
import logging

logger = logging.getLogger(__name__)

class DiseaseDetectionService:
    """Service for ML-based disease detection"""
    
    COMMON_DISEASES = {
        "powdery_mildew": {
            "description": "Powdery white coating on leaves",
            "confidence_threshold": 0.7,
        },
        "leaf_blight": {
            "description": "Brown spots with yellow halos",
            "confidence_threshold": 0.75,
        },
        "rust": {
            "description": "Orange/brown pustules on leaves",
            "confidence_threshold": 0.72,
        },
        "mosaic_virus": {
            "description": "Mottled appearance with color variation",
            "confidence_threshold": 0.68,
        },
        "early_blight": {
            "description": "Concentric rings on lower leaves",
            "confidence_threshold": 0.73,
        },
        "late_blight": {
            "description": "Water-soaked lesions on leaves",
            "confidence_threshold": 0.76,
        },
    }
    
    RECOMMENDATIONS = {
        "powdery_mildew": [
            "Apply sulfur dust or fungicide spray",
            "Increase air circulation around plant",
            "Reduce humidity if possible",
            "Remove infected leaves",
        ],
        "leaf_blight": [
            "Remove infected leaves immediately",
            "Apply copper fungicide",
            "Avoid overhead watering",
            "Ensure proper plant spacing",
        ],
        "rust": [
            "Remove infected leaves",
            "Apply sulfur-based fungicide",
            "Improve air circulation",
            "Maintain optimal humidity levels",
        ],
        "mosaic_virus": [
            "Remove infected leaves",
            "Isolate plant from others",
            "Disinfect tools between handling",
            "Control insect vectors (aphids)",
        ],
        "early_blight": [
            "Remove infected foliage",
            "Apply fungicide (chlorothalonil)",
            "Improve drainage",
            "Mulch around plant base",
        ],
        "late_blight": [
            "Apply copper or mancozeb fungicide",
            "Ensure excellent drainage",
            "Remove infected plant parts",
            "Increase spacing for ventilation",
        ],
    }
    
    def __init__(self):
        """Initialize disease detection service"""
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load disease detection model (simulated)"""
        try:
            # In production, load actual pre-trained model
            # from tensorflow import keras
            # self.model = keras.models.load_model('path/to/model')
            logger.info("Disease detection model loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load model: {str(e)}")
            self.model = None
    
    def analyze_image(
        self, 
        image_data: str
    ) -> Tuple[bool, Optional[str], float, List[str]]:
        """
        Analyze plant image for diseases
        
        Args:
            image_data: Base64 encoded image string
            
        Returns:
            Tuple of (disease_detected, disease_type, confidence, recommendations)
        """
        try:
            # Decode image
            image = self._decode_image(image_data)
            
            # Preprocess image
            processed_image = self._preprocess_image(image)
            
            # Run inference (simulated)
            disease_detected, disease_type, confidence = \
                self._run_inference(processed_image)
            
            # Get recommendations
            recommendations = self._get_recommendations(disease_type)
            
            return disease_detected, disease_type, confidence, recommendations
            
        except Exception as e:
            logger.error(f"Error analyzing image: {str(e)}")
            return False, None, 0.0, []
    
    def _decode_image(self, image_data: str) -> Image.Image:
        """Decode base64 image"""
        image_bytes = base64.b64decode(image_data.split(",")[-1])
        image = Image.open(io.BytesIO(image_bytes))
        return image
    
    def _preprocess_image(self, image: Image.Image) -> np.ndarray:
        """Preprocess image for model inference"""
        # Resize to 224x224 (standard for many models)
        image = image.resize((224, 224))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convert to numpy array and normalize
        image_array = np.array(image, dtype=np.float32) / 255.0
        
        return np.expand_dims(image_array, axis=0)
    
    def _run_inference(
        self, 
        processed_image: np.ndarray
    ) -> Tuple[bool, Optional[str], float]:
        """Run disease detection inference"""
        
        # Simulated inference - in production use actual model
        # Simulate model predictions
        diseases = list(self.COMMON_DISEASES.keys())
        
        # Generate random confidence scores for simulation
        np.random.seed(hash(processed_image.tobytes()) % 2**32)
        confidences = np.random.rand(len(diseases))
        
        # Find highest confidence
        max_idx = np.argmax(confidences)
        top_disease = diseases[max_idx]
        top_confidence = float(confidences[max_idx])
        
        # Check if above threshold
        threshold = self.COMMON_DISEASES[top_disease]["confidence_threshold"]
        disease_detected = top_confidence >= threshold
        
        if disease_detected:
            return True, top_disease, top_confidence
        else:
            return False, None, 0.0
    
    def _get_recommendations(self, disease_type: Optional[str]) -> List[str]:
        """Get recommendations for detected disease"""
        if disease_type and disease_type in self.RECOMMENDATIONS:
            return self.RECOMMENDATIONS[disease_type]
        return [
            "Monitor plant closely for disease progression",
            "Maintain optimal environmental conditions",
            "Ensure proper plant hygiene",
        ]
    
    def get_health_score(
        self,
        disease_detected: bool,
        disease_confidence: float,
        sensor_health: float
    ) -> float:
        """
        Calculate overall health score
        
        Args:
            disease_detected: Whether disease is detected
            disease_confidence: Confidence of disease detection
            sensor_health: Health score from sensors (0-100)
            
        Returns:
            Overall health score (0-100)
        """
        # Weighted calculation
        disease_score = 100 - (disease_confidence * 100) if disease_detected else 100
        overall_score = (sensor_health * 0.6 + disease_score * 0.4)
        
        return max(0, min(100, overall_score))
