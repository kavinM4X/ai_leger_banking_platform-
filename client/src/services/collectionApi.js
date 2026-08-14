import axios from 'axios';
import { BACKEND_URL } from '../config/api';

const API_BASE_URL = `${BACKEND_URL}/api/collections`;

export const fetchCustomerAndLoans = async (customerId) => {
  const response = await axios.get(`${API_BASE_URL}/customer/${customerId}`);
  return response.data;
};

export const generateCallScript = async (customerId, loanId) => {
  const response = await axios.post(`${API_BASE_URL}/generate`, { customerId, loanId });
  return response.data;
};
