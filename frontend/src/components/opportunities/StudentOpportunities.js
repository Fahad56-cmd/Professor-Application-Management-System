import React, { useState, useEffect } from "react";
import { getOpenOpportunities, getOpportunityDetail, applyToOpportunity } from "../../utils/api";

const StudentOpportunities = () => {
  const [opportunities, setOpportunities] = useState([]);
  const [selectedOpp, setSelectedOpp] = useState(null);
  const [typeFilter, setTypeFilter] = useState("");
  const [domainFilter, setDomainFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadOpportunities();
  }, [typeFilter, domainFilter]);

  const loadOpportunities = async () => {
    setLoading(true);
    setError(null);
    setSelectedOpp(null);
    try {
      const filters = {};
      if (typeFilter) filters.opp_type = typeFilter;
      if (domainFilter) filters.domain = domainFilter;
      const data = await getOpenOpportunities(filters);
      setOpportunities(data || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleViewDetails = async (opportunityId) => {
    try {
      const detail = await getOpportunityDetail(opportunityId);
      setSelectedOpp(detail);
    } catch (err) {
      setError(err.message);
    }
  };

  if (selectedOpp) {
    return (
      <div style={{ padding: "2rem", maxWidth: "800px", margin: "0 auto" }}>
        <button
          onClick={() => setSelectedOpp(null)}
          style={{
            marginBottom: "1rem",
            padding: "0.5rem 1rem",
            backgroundColor: "#666",
            color: "white",
            border: "none",
            borderRadius: "4px",
            cursor: "pointer",
          }}
        >
          Back to List
        </button>

        <div
          style={{
            border: "1px solid #ddd",
            borderRadius: "8px",
            padding: "1.5rem",
          }}
        >
          <h2>{selectedOpp.title}</h2>
          <p style={{ color: "#666", marginBottom: "1rem" }}>
            Posted by Professor • {new Date(selectedOpp.created_at).toLocaleDateString()}
          </p>

          <div style={{ marginBottom: "1rem" }}>
            <strong>Type:</strong> {selectedOpp.type}
          </div>
          <div style={{ marginBottom: "1rem" }}>
            <strong>Domain:</strong> {selectedOpp.domain}
          </div>
          <div style={{ marginBottom: "1rem" }}>
            <strong>Number of Openings:</strong> {selectedOpp.num_openings}
          </div>
          <div style={{ marginBottom: "1rem" }}>
            <strong>Deadline:</strong>{" "}
            {new Date(selectedOpp.deadline).toLocaleDateString()}
          </div>
          <div style={{ marginBottom: "1rem" }}>
            <strong>Min Z-Index Threshold:</strong>{" "}
            {selectedOpp.min_zindex_threshold}
          </div>

          <div style={{ marginTop: "1.5rem" }}>
            <h3>Description</h3>
            <p>{selectedOpp.description}</p>
          </div>

          {selectedOpp.required_qualifications && (
            <div style={{ marginTop: "1rem" }}>
              <h3>Required Qualifications</h3>
              <p>{selectedOpp.required_qualifications}</p>
            </div>
          )}

          <button
            onClick={async () => {
              if (selectedOpp.alreadyApplied) {
                alert('You have already applied to this opportunity.');
                return;
              }
              const motivation = window.prompt('Optional: Brief motivation statement (or leave blank)');
              try {
                await applyToOpportunity(selectedOpp.opportunity_id, motivation);
                alert('Application submitted successfully!');
                setSelectedOpp({ ...selectedOpp, alreadyApplied: true });
                // reload opportunities list lightly
                loadOpportunities();
              } catch (err) {
                alert(err.message);
              }
            }}
            style={{
              marginTop: "2rem",
              padding: "0.75rem 1.5rem",
              backgroundColor: "#4CAF50",
              color: "white",
              border: "none",
              borderRadius: "4px",
              cursor: "pointer",
              fontSize: "1rem",
            }}
          >
            {selectedOpp.alreadyApplied ? 'Applied' : 'Apply Now'}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div style={{ padding: "2rem" }}>
      <h2>Available Opportunities</h2>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1fr 1fr 1fr",
          gap: "1rem",
          marginBottom: "2rem",
        }}
      >
        <div>
          <label>
            Filter by Type:
            <select
              value={typeFilter}
              onChange={(e) => setTypeFilter(e.target.value)}
              style={{
                width: "100%",
                padding: "0.5rem",
                marginTop: "0.25rem",
              }}
            >
              <option value="">All Types</option>
              <option value="RESEARCH">Research</option>
              <option value="SCHOLARSHIP">Scholarship</option>
              <option value="JOB">Job</option>
            </select>
          </label>
        </div>

        <div>
          <label>
            Filter by Domain:
            <input
              type="text"
              value={domainFilter}
              onChange={(e) => setDomainFilter(e.target.value)}
              placeholder="e.g., AI, Biology"
              style={{
                width: "100%",
                padding: "0.5rem",
                marginTop: "0.25rem",
              }}
            />
          </label>
        </div>

        <div style={{ alignSelf: "flex-end" }}>
          <button
            onClick={loadOpportunities}
            style={{
              width: "100%",
              padding: "0.5rem",
              backgroundColor: "#2196F3",
              color: "white",
              border: "none",
              borderRadius: "4px",
              cursor: "pointer",
            }}
          >
            Search
          </button>
        </div>
      </div>

      {error && (
        <div style={{ color: "red", marginBottom: "1rem" }}>
          Error: {error}
        </div>
      )}

      {loading ? (
        <p>Loading opportunities...</p>
      ) : opportunities.length === 0 ? (
        <p>No open opportunities found matching your criteria.</p>
      ) : (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))",
            gap: "1rem",
          }}
        >
          {opportunities.map((opp) => (
            <div
              key={opp.opportunity_id}
              style={{
                border: "1px solid #ddd",
                borderRadius: "8px",
                padding: "1rem",
                boxShadow: "0 2px 4px rgba(0,0,0,0.1)",
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h3 style={{ margin: 0 }}>{opp.title}</h3>
                <div style={{ padding: '0.25rem 0.5rem', borderRadius: '12px', backgroundColor: opp.status === 'OPEN' ? '#e8f5e9' : '#fff3e0', color: opp.status === 'OPEN' ? '#2e7d32' : '#bf360c', fontWeight: '600' }}>{opp.status}</div>
              </div>
              <p style={{ color: "#666", margin: "0.5rem 0" }}>
                <strong>{opp.type}</strong> • {opp.domain}
              </p>
              <p style={{ margin: "0.5rem 0" }}>
                <strong>Openings:</strong> {opp.num_openings}
              </p>
              <p style={{ margin: "0.5rem 0" }}>
                <strong>Deadline:</strong>{" "}
                {new Date(opp.deadline).toLocaleDateString()}
              </p>
              <p style={{ margin: "0.5rem 0", color: "#888", fontSize: "0.9rem" }}>
                Min Score: {opp.min_zindex_threshold}
              </p>
              <button
                onClick={() => handleViewDetails(opp.opportunity_id)}
                style={{
                  marginTop: "1rem",
                  width: "100%",
                  padding: "0.5rem",
                  backgroundColor: "#4CAF50",
                  color: "white",
                  border: "none",
                  borderRadius: "4px",
                  cursor: "pointer",
                }}
              >
                View Details
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default StudentOpportunities;
