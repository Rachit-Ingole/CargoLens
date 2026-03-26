export type Page = 'landing' | 'brain' | 'results';

export interface Detection {
  class: string;
  confidence: number;
  bbox: {
    x1: number;
    y1: number;
    x2: number;
    y2: number;
  };
}

export interface PredictResponse {
  filename: string;
  num_threats: number;
  risk_score: number;
  flagged: boolean;
  detections: Detection[];
  weights_path: string;
  annotated_image_base64: string;
}

export interface ScanResult {
  imageUrl: string;
  riskScore: number;
  harmfulItems: number;
  detections: string[];
  insight: string;
  backendFilename: string;
  documentName: string | null;
  flagged: boolean;
}
