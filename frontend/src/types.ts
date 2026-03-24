export type Page = 'landing' | 'brain' | 'results';

export interface ScanResult {
  imageUrl: string;
  riskScore: number;
  detections: string[];
  insight: string;
}
