import React, { useState, useEffect } from "react";
import { getAuthToken, setAuthToken, clearAuthToken, login } from "./utils/api";
import ProfessorOpportunities from "./components/opportunities/ProfessorOpportunities";
import StudentOpportunities from "./components/opportunities/StudentOpportunities";
import CreateOpportunity from "./components/opportunities/CreateOpportunity";

function App() {
  const [userRole, setUserRole] = useState(null);
  const [view, setView] = useState("home");
  const [token, setToken] = useState(getAuthToken());

  useEffect(() => {
    // Try to get role from localStorage if token exists
    if (token) {
      const roleFromStorage = localStorage.getItem("userRole");
      if (roleFromStorage) {
        setUserRole(roleFromStorage);
      }
    }
  }, [token]);

  const handleLogin = async (role) => {
    const credentials = {
      professor: { email: "sarah.chen@university.edu", password: "password123" },
      student: { email: "alice.johnson@student.edu", password: "password123" },
    }[role];

    try {
      const tokenResponse = await login(credentials.email, credentials.password);
      setToken(tokenResponse.access_token);
      setAuthToken(tokenResponse.access_token);
      setUserRole(role);
      localStorage.setItem("userRole", role);
      setView(role === "professor" ? "opportunities" : "browse");
    } catch (error) {
      alert("Login failed. Please check backend availability.");
      console.error(error);
    }
  };

  const handleLogout = () => {
    setUserRole(null);
    setToken(null);
    clearAuthToken();
    localStorage.removeItem("userRole");
    setView("home");
  };

  return (
    <div style={{ fontFamily: "Arial, sans-serif" }}>
      {/* Header Navigation */}
      <div
        style={{
          backgroundColor: "#333",
          color: "white",
          padding: "0.5rem 1rem",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          borderBottom: '3px solid #444'
        }}
      >
        <h1 style={{ margin: 0, fontSize: '1.25rem' }}>Carrier Bird</h1>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          {userRole ? (
            <>
              <span style={{ marginRight: "0.5rem" }}>
                Logged in as: <strong>{userRole.toUpperCase()}</strong>
              </span>
              <button
                onClick={handleLogout}
                style={{
                  padding: "0.4rem 0.75rem",
                  backgroundColor: "#f44336",
                  color: "white",
                  border: "none",
                  borderRadius: "4px",
                  cursor: "pointer",
                }}
              >
                Logout
              </button>
            </>
          ) : null}
        </div>
      </div>

      {/* Main Content */}
      <div>
        {!userRole ? (
          // Login View
          <div
            style={{
              padding: "4rem",
              textAlign: "center",
              maxWidth: "600px",
              margin: "2rem auto",
            }}
          >
            <h2>Welcome to Carrier Bird</h2>
            <p>
              A student scholarship and opportunity matching platform.
            </p>

            <div style={{ marginTop: "2rem", display: "flex", gap: "1rem", justifyContent: "center" }}>
              <button
                onClick={() => handleLogin("professor")}
                style={{
                  padding: "1rem 2rem",
                  fontSize: "1rem",
                  backgroundColor: "#2196F3",
                  color: "white",
                  border: "none",
                  borderRadius: "4px",
                  cursor: "pointer",
                }}
              >
                Demo: Login as Professor
              </button>
              <button
                onClick={() => handleLogin("student")}
                style={{
                  padding: "1rem 2rem",
                  fontSize: "1rem",
                  backgroundColor: "#4CAF50",
                  color: "white",
                  border: "none",
                  borderRadius: "4px",
                  cursor: "pointer",
                }}
              >
                Demo: Login as Student
              </button>
            </div>

            <div style={{ marginTop: "2rem", textAlign: "left", backgroundColor: "#f5f5f5", padding: "1.5rem", borderRadius: "8px" }}>
              <h3>Feature Overview</h3>
              <h4>Professor Features:</h4>
              <ul>
                <li>Create opportunities (Research, Scholarship, Job)</li>
                <li>View your opportunities with status filtering</li>
                <li>Publish drafted opportunities</li>
                <li>Close open opportunities</li>
                <li>Delete draft opportunities</li>
                <li>View applicants for each opportunity</li>
                <li>Shortlist, Accept, or Reject applicants</li>
              </ul>
              <h4>Student Features:</h4>
              <ul>
                <li>Browse all open opportunities</li>
                <li>Filter by type and domain</li>
                <li>View detailed opportunity information</li>
                <li>Apply to opportunities with optional motivation statement</li>
                <li>Duplicate application prevention</li>
              </ul>
            </div>
          </div>
        ) : userRole === "professor" ? (
          // Professor View
          <div>
            {view === "opportunities" && (
              <ProfessorOpportunities
                onCreateClick={() => setView("create")}
              />
            )}
            {view === "create" && (
              <CreateOpportunity
                onSuccess={() => {
                  setView("opportunities");
                }}
                onCancel={() => setView("opportunities")}
              />
            )}
          </div>
        ) : (
          // Student View
          <StudentOpportunities />
        )}
      </div>
    </div>
  );
}

export default App;
