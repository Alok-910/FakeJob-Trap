export type PredictionRequest = {
  job_title?: string;
  company_profile?: string;
  job_description?: string;
  requirements?: string;
  benefits?: string;
};

export type PredictionResponse = {
  label: 0 | 1;
  prediction: 'potentially legitimate' | 'potentially fraudulent';
  score: number;
  score_interpretation: 'uncalibrated sigmoid score; not a calibrated probability';
  advisory_message: string;
  model_identifier: string;
  disclaimer: string;
};

export type HealthResponse = {
  api_status: 'ok';
  model_loaded: boolean;
  model_name: string;
  device: string;
};

export type JobField = keyof PredictionRequest;

export const FIELD_NAMES: Record<JobField, string> = {
  job_title: 'Job title',
  company_profile: 'Company profile',
  job_description: 'Job description',
  requirements: 'Requirements',
  benefits: 'Benefits',
};

export const MAX_CHARACTERS = 20_000;
export const MAX_UPLOAD_BYTES = 5 * 1024 * 1024;
