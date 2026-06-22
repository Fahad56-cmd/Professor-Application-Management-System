import React, { useState, useEffect } from "react";
import {
  getMyOpportunities,
  publishOpportunity,
  closeOpportunity,
  deleteOpportunity,
  getApplicationsForOpportunity,
  updateApplicationStatus,
} from "../../utils/api";

const ProfessorOpportunities = ({ onCreateClick }) => {
  const [opportunities, setOpportunities] = useState([]);
  const [statusFilter, setStatusFilter] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadOpportunities();
  }, [statusFilter]);

  const loadOpportunities = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getMyOpportunities(statusFilter);
      setOpportunities(data || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handlePublish = async (opportunityId) => {
    try {
      await publishOpportunity(opportunityId);
      loadOpportunities();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleClose = async (opportunityId) => {
    try {
      await closeOpportunity(opportunityId);
      loadOpportunities();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (opportunityId) => {
    if (window.confirm("Are you sure you want to delete this opportunity?")) {
      try {
        await deleteOpportunity(opportunityId);
        loadOpportunities();
      } catch (err) {
        setError(err.message);
      }
    }
  };

  // Applications view state
  const [showApplicationsFor, setShowApplicationsFor] = useState(null);
  const [applications, setApplications] = useState([]);
  const [appsLoading, setAppsLoading] = useState(false);

  const loadApplications = async (opportunityId) => {
    setAppsLoading(true);
    setError(null);
    try {
      const data = await getApplicationsForOpportunity(opportunityId);
      setApplications(data || []);
      setShowApplicationsFor(opportunityId);
    } catch (err) {
      setError(err.message);
    } finally {
      setAppsLoading(false);
    }
  };

  const handleUpdateStatus = async (opportunityId, applicationId, newStatus) => {
    try {
      await updateApplicationStatus(opportunityId, applicationId, newStatus);
      // Refresh application list
      const data = await getApplicationsForOpportunity(opportunityId);
      setApplications(data || []);
    } catch (err) {
      setError(err.message);
    }
  };

  const statusBadgeStyle = (appStatus) => {
    const colors = {
      APPLIED: { background: "#e3f2fd", color: "#1565c0" },
      SHORTLISTED: { background: "#e8f5e9", color: "#2e7d32" },
      ACCEPTED: { background: "#f3e5f5", color: "#6a1b9a" },
      REJECTED: { background: "#ffebee", color: "#c62828" },
      ASSESSMENT_PENDING: { background: "#fff3e0", color: "#e65100" },
      INTERVIEW_SCHEDULED: { background: "#fce4ec", color: "#880e4f" },
    };
    const c = colors[appStatus] || { background: "#f5f5f5", color: "#333" };
    return {
      display: "inline-block",
      padding: "0.2rem 0.6rem",
      borderRadius: "12px",
      fontSize: "0.8rem",
      fontWeight: "bold",
      ...c,
    };
  };

  return (
    <div style={{ padding: "2rem" }}>
      <h2>My Opportunities</h2>

      <button
        onClick={onCreateClick}
        style={{
          marginBottom: "1rem",
          padding: "0.5rem 1rem",
          backgroundColor: "#4CAF50",
          color: "white",
          border: "none",
          borderRadius: "4px",
          cursor: "pointer",
        }}
      >
        Create New Opportunity
      </button>

      <div style={{ marginBottom: "1rem" }}>
        <label>
          Filter by Status:
          <select
            value={statusFilter || ""}
            onChange={(e) => setStatusFilter(e.target.value || null)}
            style={{ marginLeft: "0.5rem" }}
          >
            <option value="">All</option>
            <option value="DRAFT">Draft</option>
            <option value="OPEN">Open</option>
            <option value="CLOSED">Closed</option>
          </select>
        </label>
      </div>

      {error && (
        <div style={{ color: "red", marginBottom: "1rem" }}>
          Error: {error}
        </div>
      )}

      {loading ? (
        <p>Loading opportunities...</p>
      ) : opportunities.length === 0 ? (
        <p>No opportunities found.</p>
      ) : (
        <table
          style={{
            width: "100%",
            borderCollapse: "collapse",
            marginTop: "1rem",
          }}
        >
          <thead>
            <tr style={{ backgroundColor: "#f2f2f2" }}>
              <th style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                Title
              </th>
              <th style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                Type
              </th>
              <th style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                Status
              </th>
              <th style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                Deadline
              </th>
              <th style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                Actions
              </th>
            </tr>
          </thead>
          <tbody>
            {opportunities.map((opp) => (
              <tr key={opp.opportunity_id}>
                <td style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                  {opp.title}
                </td>
                <td style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                  {opp.type}
                </td>
                <td style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                  {opp.status}
                </td>
                <td style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                  {new Date(opp.deadline).toLocaleDateString()}
                </td>
                <td style={{ border: "1px solid #ddd", padding: "0.5rem" }}>
                  {opp.status === "DRAFT" && (
                    <>
                      <button
                        onClick={() => handlePublish(opp.opportunity_id)}
                        style={{
                          marginRight: "0.5rem",
                          padding: "0.25rem 0.5rem",
                          backgroundColor: "#2196F3",
                          color: "white",
                          border: "none",
                          borderRadius: "3px",
                          cursor: "pointer",
                        }}
                      >
                        Publish
                      </button>
                      <button
                        onClick={() => handleDelete(opp.opportunity_id)}
                        style={{
                          padding: "0.25rem 0.5rem",
                          backgroundColor: "#f44336",
                          color: "white",
                          border: "none",
                          borderRadius: "3px",
                          cursor: "pointer",
                        }}
                      >
                        Delete
                      </button>
                    </>
                  )}
                  {opp.status === "OPEN" && (
                    <>
                      <button
                        onClick={() => handleClose(opp.opportunity_id)}
                        style={{
                          marginRight: "0.5rem",
                          padding: "0.25rem 0.5rem",
                          backgroundColor: "#FF9800",
                          color: "white",
                          border: "none",
                          borderRadius: "3px",
                          cursor: "pointer",
                        }}
                      >
                        Close
                      </button>
                    </>
                  )}
                  {(opp.status === "OPEN" || opp.status === "CLOSED") && (
                    <button
                      onClick={() => loadApplications(opp.opportunity_id)}
                      style={{
                        padding: "0.25rem 0.5rem",
                        backgroundColor: "#2196F3",
                        color: "white",
                        border: "none",
                        borderRadius: "3px",
                        cursor: "pointer",
                      }}
                    >
                      View Applications
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {showApplicationsFor && (
        <div style={{ marginTop: '1.5rem' }}>
          <button onClick={() => { setShowApplicationsFor(null); setApplications([]); }} style={{ marginBottom: '0.5rem' }}>Back to Opportunities</button>
          <h3>Applications</h3>
          {appsLoading ? <p>Loading applications...</p> : (
            applications.length === 0 ? <p>No applications yet.</p> : (
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead>
                  <tr style={{ backgroundColor: '#f9f9f9' }}>
                    <th style={{ border: '1px solid #ddd', padding: '0.5rem' }}>Applicant</th>
                    <th style={{ border: '1px solid #ddd', padding: '0.5rem' }}>Email</th>
                    <th style={{ border: '1px solid #ddd', padding: '0.5rem' }}>Motivation</th>
                    <th style={{ border: '1px solid #ddd', padding: '0.5rem' }}>Status</th>
                    <th style={{ border: '1px solid #ddd', padding: '0.5rem' }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {applications.map(app => (
                    <tr key={app.application_id}>
                      <td style={{ border: '1px solid #ddd', padding: '0.5rem' }}>{app.applicant?.name || app.student_id}</td>
                      <td style={{ border: '1px solid #ddd', padding: '0.5rem' }}>{app.applicant?.email || ''}</td>
                      <td style={{ border: '1px solid #ddd', padding: '0.5rem' }}>{app.motivation_statement || ''}</td>
                      <td style={{ border: '1px solid #ddd', padding: '0.5rem' }}>
                        <span style={statusBadgeStyle(app.status)}>{app.status}</span>
                      </td>
                      <td style={{ border: '1px solid #ddd', padding: '0.5rem' }}>
                        {app.status !== 'SHORTLISTED' && (
                          <button
                            onClick={() => handleUpdateStatus(showApplicationsFor, app.application_id, 'SHORTLISTED')}
                            style={{ marginRight: '0.4rem', padding: '0.2rem 0.5rem', backgroundColor: '#4CAF50', color: 'white', border: 'none', borderRadius: '3px', cursor: 'pointer', fontSize: '0.8rem' }}
                          >
                            Shortlist
                          </button>
                        )}
                        {app.status !== 'ACCEPTED' && (
                          <button
                            onClick={() => handleUpdateStatus(showApplicationsFor, app.application_id, 'ACCEPTED')}
                            style={{ marginRight: '0.4rem', padding: '0.2rem 0.5rem', backgroundColor: '#9c27b0', color: 'white', border: 'none', borderRadius: '3px', cursor: 'pointer', fontSize: '0.8rem' }}
                          >
                            Accept
                          </button>
                        )}
                        {app.status !== 'REJECTED' && (
                          <button
                            onClick={() => handleUpdateStatus(showApplicationsFor, app.application_id, 'REJECTED')}
                            style={{ padding: '0.2rem 0.5rem', backgroundColor: '#f44336', color: 'white', border: 'none', borderRadius: '3px', cursor: 'pointer', fontSize: '0.8rem' }}
                          >
                            Reject
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )
          )}
        </div>
      )}
    </div>
  );
};

export default ProfessorOpportunities;
