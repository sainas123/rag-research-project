import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

export const getSystemStatus = () => axios.get(`${API_BASE}/system/status`).then(r => r.data);

// Documents API
export const getDocuments = () => axios.get(`${API_BASE}/documents`).then(r => r.data);
export const uploadDocument = (formData) => axios.post(`${API_BASE}/documents/upload`, formData).then(r => r.data);
export const deleteDocument = (id) => axios.delete(`${API_BASE}/documents/${id}`).then(r => r.data);
export const reindexCorpus = () => axios.post(`${API_BASE}/documents/reindex`).then(r => r.data);

// Questions API
export const getQuestions = () => axios.get(`${API_BASE}/questions`).then(r => r.data);
export const createQuestion = (data) => axios.post(`${API_BASE}/questions`, data).then(r => r.data);
export const updateQuestion = (id, data) => axios.put(`${API_BASE}/questions/${id}`, data).then(r => r.data);
export const deleteQuestion = (id) => axios.delete(`${API_BASE}/questions/${id}`).then(r => r.data);
export const importQuestionsFile = (formData, replace = false) =>
  axios.post(`${API_BASE}/questions/import-file?replace=${replace}`, formData).then(r => r.data);

// Testing & Experiments
export const testSingleQuestion = (data) => axios.post(`${API_BASE}/test/single`, data).then(r => r.data);
export const runExperiment = (data) => axios.post(`${API_BASE}/experiments/run`, data).then(r => r.data);
export const runPrimaryMatrix = (skipExisting = true) =>
  axios.post(`${API_BASE}/experiments/run-matrix?skip_existing=${skipExisting}`).then(r => r.data);
export const getExperiments = () => axios.get(`${API_BASE}/experiments`).then(r => r.data);
export const getExperimentDetails = (id) => axios.get(`${API_BASE}/experiments/${id}`).then(r => r.data);
export const deleteExperiment = (id) => axios.delete(`${API_BASE}/experiments/${id}`).then(r => r.data);

// Results & Evaluation
export const getResults = (expId) => axios.get(`${API_BASE}/results?experiment_id=${expId}`).then(r => r.data);
export const getMatrixSummary = () => axios.get(`${API_BASE}/results/summary`).then(r => r.data);
export const getStatistics = () => axios.get(`${API_BASE}/results/statistics`).then(r => r.data);
export const saveEvaluation = (data) => axios.post(`${API_BASE}/evaluations`, data).then(r => r.data);

// Exports
export const getCsvExportUrl = (expId = '') => `${API_BASE}/exports/csv?experiment_id=${expId}`;
export const getJsonExportUrl = (expId) => `${API_BASE}/exports/json?experiment_id=${expId}`;
