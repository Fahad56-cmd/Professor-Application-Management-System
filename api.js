const API_URL = "http://localhost:8000/api";

// Store token in localStorage
let authToken = localStorage.getItem("authToken");

export const setAuthToken = (token) => {
  authToken = token;
  localStorage.setItem("authToken", token);
};

export const getAuthToken = () => authToken;

export const clearAuthToken = () => {
  authToken = null;
  localStorage.removeItem("authToken");
};

// Helper function for API calls
const apiCall = async (endpoint, options = {}) => {
  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  if (authToken) {
    headers["Authorization"] = `Bearer ${authToken}`;
  }

  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || `API Error: ${response.status}`);
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
};

// Authentication
export const register = (userData) => {
  const endpoint = userData.role === "student" 
    ? "/auth/register/student" 
    : "/auth/register/professor";
  return apiCall(endpoint, {
    method: "POST",
    body: JSON.stringify({
      name: userData.name,
      email: userData.email,
      password: userData.password,
      institution: userData.institution,
      degree_program: userData.degree_program,
      department: userData.department,
    }),
  });
};

export const login = (email, password) => {
  const formData = new FormData();
  formData.append("username", email);
  formData.append("password", password);

  return fetch(`${API_URL}/auth/login`, {
    method: "POST",
    body: formData,
  })
    .then((res) => {
      if (!res.ok) throw new Error("Login failed");
      return res.json();
    });
};

// Professor Opportunities
export const createOpportunity = (opportunityData) => {
  return apiCall("/professor/opportunities", {
    method: "POST",
    body: JSON.stringify(opportunityData),
  });
};

export const getMyOpportunities = (statusFilter = null) => {
  let endpoint = "/professor/opportunities";
  if (statusFilter) {
    endpoint += `?status_filter=${statusFilter}`;
  }
  return apiCall(endpoint);
};

export const getOpportunity = (opportunityId) => {
  return apiCall(`/professor/opportunities/${opportunityId}`);
};

export const updateOpportunity = (opportunityId, updateData) => {
  return apiCall(`/professor/opportunities/${opportunityId}`, {
    method: "PUT",
    body: JSON.stringify(updateData),
  });
};

export const publishOpportunity = (opportunityId) => {
  return apiCall(`/professor/opportunities/${opportunityId}/publish`, {
    method: "POST",
  });
};

export const closeOpportunity = (opportunityId) => {
  return apiCall(`/professor/opportunities/${opportunityId}/close`, {
    method: "POST",
  });
};

export const deleteOpportunity = (opportunityId) => {
  return apiCall(`/professor/opportunities/${opportunityId}`, {
    method: "DELETE",
  });
};

// Student Opportunities
export const getOpenOpportunities = (filters = {}) => {
  let endpoint = "/student/opportunities";
  const params = new URLSearchParams();
  if (filters.opp_type) params.append("opp_type", filters.opp_type);
  if (filters.domain) params.append("domain", filters.domain);
  
  if (params.toString()) {
    endpoint += `?${params.toString()}`;
  }
  return apiCall(endpoint);
};

export const getOpportunityDetail = (opportunityId) => {
  return apiCall(`/student/opportunities/${opportunityId}`);
};

export const applyToOpportunity = (opportunityId, motivation_statement = null) => {
  return apiCall(`/student/opportunities/${opportunityId}/apply`, {
    method: "POST",
    body: JSON.stringify({ motivation_statement }),
  });
};

// Professor: list applications for an opportunity
export const getApplicationsForOpportunity = (opportunityId) => {
  return apiCall(`/professor/opportunities/${opportunityId}/applications`);
};

// Professor: update application status (SHORTLISTED, REJECTED, ACCEPTED)
export const updateApplicationStatus = (opportunityId, applicationId, status) => {
  return apiCall(`/professor/opportunities/${opportunityId}/applications/${applicationId}`, {
    method: "PUT",
    body: JSON.stringify({ status }),
  });
};

// Student: get own applications with status
export const getMyApplications = () => {
  return apiCall("/student/my-applications");
};
