import axios from 'axios';

const API_URL = 'http://localhost:8000/api/v1';

export const uploadJD = async (content) => {
    return axios.post(`${API_URL}/job-description`, { content });
};

export const uploadCV = async (content) => {
    return axios.post(`${API_URL}/cv`, { content, filename: "cv.txt" });
};

export const initiateWorkflow = async (formData) => {
    return axios.post(`${API_URL}/workflow/start`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
};

export const getStatus = async (candidateId) => {
    return axios.get(`${API_URL}/candidate/${candidateId}`);
};

export const submitReview = async (candidateId, approved, feedback) => {
    return axios.post(`${API_URL}/review`, { candidate_id: candidateId, approved, feedback });
};

export const sendChatMessage = async (candidateId, question) => {
    return axios.post(`${API_URL}/chat/${candidateId}`, { question });
};
