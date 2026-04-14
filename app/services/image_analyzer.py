import os
import random
from PIL import Image
from PIL.ExifTags import TAGS

class ImageAnalyzer:
    def __init__(self):
        # Professional forensics: check for known editing tools
        self.editing_software = ['Adobe Photoshop', 'GIMP', 'CorelDRAW', 'Lightroom', 'Pixlr', 'Canva']
    
    def get_file_properties(self, filepath):
        """Extract basic technical properties of the image file."""
        props = {}
        try:
            with Image.open(filepath) as img:
                props['format'] = img.format
                props['mode'] = img.mode
                props['width'], props['height'] = img.size
                props['resolution'] = f"{props['width']} x {props['height']}"
            
            # File size from OS
            size_bytes = os.path.getsize(filepath)
            props['size_kb'] = round(size_bytes / 1024, 2)
            props['size_mb'] = round(size_bytes / (1024 * 1024), 2)
        except Exception as e:
            props['error'] = str(e)
        return props

    def extract_metadata(self, filepath):
        """Extract EXIF metadata using Pillow."""
        metadata = {}
        try:
            with Image.open(filepath) as img:
                info = img.getexif()
                if info:
                    for tag, value in info.items():
                        decoded = TAGS.get(tag, tag)
                        if decoded != 'MakerNote' and not isinstance(value, bytes):
                            metadata[decoded] = str(value)
        except Exception:
            pass
        return metadata

    def perform_forensic_assessment(self, metadata, original_filename, properties):
        """
        Technically correct risk assessment based on forensic indicators.
        Returns a score (0-100) and specific evidence findings.
        """
        findings = []
        risk_score = 0
        
        # 1. Metadata Presence
        if not metadata:
            findings.append('CRITICAL: EXIF metadata is missing. This usually indicates the image was stripped by social media filters or intentionally cleaned to hide origin/camera data.')
            risk_score += 30
        else:
            findings.append('INFO: EXIF metadata detected. Original camera/software headers are present.')
        
        # 2. Software Signature Check
        software = metadata.get('Software', '')
        if software:
            for tool in self.editing_software:
                if tool.lower() in software.lower():
                    findings.append(f'WARNING: Image editing software signature detected: {software}. This indicates post-processing or intentional manipulation.')
                    risk_score += 45
                    break
        
        # 3. Filename Analysis
        # Check if the filename looks like a social media export (e.g. WhatsApp, FB)
        fn_lower = original_filename.lower()
        if 'whatsapp' in fn_lower or 'wa' in fn_lower and '_' in fn_lower:
            findings.append('NOTICE: Filename format matches social media export (WhatsApp). Evidence chain may be compromised.')
            if not metadata: risk_score += 10
            
        # 4. Timestamp Discrepancy
        dt_orig = metadata.get('DateTimeOriginal')
        dt_mod = metadata.get('DateTime')
        if dt_orig and dt_mod and dt_orig != dt_mod:
            findings.append(f'WARNING: Temporal discrepancy detected. Original: {dt_orig} | Last Modified: {dt_mod}. Internal file integrity may be altered.')
            risk_score += 15
            
        if risk_score == 0:
            findings.append('STATUS: No immediate forensic anomalies detected in file structure.')
            
        return {'findings': findings, 'score': min(risk_score, 100)}

    def analyze(self, filepath, original_filename):
        """Orchestrator for realistic forensic analysis."""
        properties = self.get_file_properties(filepath)
        metadata = self.extract_metadata(filepath)
        assessment = self.perform_forensic_assessment(metadata, original_filename, properties)
        
        score = assessment['score']
        if score >= 65:
            level = 'high'
        elif score >= 25:
            level = 'medium'
        else:
            level = 'low'
            
        # Combine properties and assessment into 'tampering' for DB storage
        forensic_data = assessment.copy()
        forensic_data['properties'] = properties
            
        return {
            'risk_score': score,
            'risk_level': level,
            'metadata': metadata,
            'tampering': forensic_data, 
            'reverse_search': {'matches': [], 'simulation': False, 'message': 'Reverse search omitted for accuracy.'}
        }
