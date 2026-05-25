import React, { useEffect, useState, useRef } from 'react';
import cytoscape from 'cytoscape';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import Sidebar from '../components/Sidebar';

/**
 * Memory Graph Visualization Page
 * 
 * Displays memories as a network graph where:
 * - Nodes = Memories
 * - Edges = Semantic relationships (similarity > 0.55)
 * - Uses Cytoscape.js for interactive visualization
 */
const MemoryGraphPage = () => {
  const [graphData, setGraphData] = useState(null);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedNode, setSelectedNode] = useState(null);
  const cyRef = useRef(null);
  const containerRef = useRef(null);
  const navigate = useNavigate();

  // Fetch graph data from backend
  useEffect(() => {
    const fetchGraphData = async () => {
      try {
        setLoading(true);
        const token = localStorage.getItem('token');
        const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
        
        if (!token) {
          console.error('[GRAPH] No token found in localStorage');
          navigate('/login');
          return;
        }

        console.log('[GRAPH] Fetching graph data with token:', token.substring(0, 20) + '...');
        
        const response = await axios.get(
          `${API_BASE_URL}/graph-data`,
          {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json'
            }
          }
        );

        console.log('[GRAPH] Graph data received:', response.data);
        setGraphData(response.data);
        setStats(response.data.stats);
        setError(null);
      } catch (err) {
        console.error('[GRAPH] Error fetching graph data:', err);
        const errorMessage = err.response?.data?.detail || err.message || 'Unknown error';
        setError('Failed to load memory graph. ' + errorMessage);
        
        if (err.response?.status === 401) {
          console.error('[GRAPH] Unauthorized - token may be invalid. Redirecting to login.');
          navigate('/login');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchGraphData();
  }, [navigate]);

  // Initialize Cytoscape when graph data is loaded
  useEffect(() => {
    if (!graphData || !containerRef.current) return;

    // Prepare data for Cytoscape
    const elements = [
      ...graphData.nodes.map(node => ({
        data: {
          id: node.id.toString(),
          label: node.label,
          category: node.category,
          mood: node.mood,
          importance: node.importance
        }
      })),
      ...graphData.edges.map(edge => ({
        data: {
          source: edge.source.toString(),
          target: edge.target.toString()
        }
      }))
    ];

    // Create Cytoscape instance
    const cy = cytoscape({
      container: containerRef.current,
      elements: elements,
      style: [
        {
          selector: 'node',
          style: {
            'background-color': '#D4AF37',
            'label': 'data(label)',
            'text-valign': 'center',
            'text-halign': 'center',
            'width': '60px',
            'height': '60px',
            'font-size': '12px',
            'color': '#0B0B0B',
            'border-width': '2px',
            'border-color': '#0B0B0B',
            'text-wrap': 'wrap',
            'text-max-width': '55px'
          }
        },
        {
          selector: 'node:hover',
          style: {
            'background-color': '#FFD700',
            'width': '75px',
            'height': '75px',
            'z-index': 999
          }
        },
        {
          selector: 'node:selected',
          style: {
            'background-color': '#8B6F47',
            'width': '80px',
            'height': '80px',
            'border-color': '#D4AF37',
            'border-width': '3px'
          }
        },
        {
          selector: 'edge',
          style: {
            'line-color': '#666666',
            'target-arrow-color': '#666666',
            'width': '2px',
            'opacity': 0.6
          }
        },
        {
          selector: 'edge:hover',
          style: {
            'line-color': '#D4AF37',
            'width': '3px',
            'opacity': 1
          }
        }
      ],
      layout: {
        name: 'cose',
        directed: false,
        animate: true,
        animationDuration: 500,
        randomize: false,
        componentSpacing: 100,
        nodeSpacing: 50,
        gravity: 0.5,
        cooling: 0.99
      },
      wheelSensitivity: 0.1,
      minZoom: 0.1,
      maxZoom: 3
    });

    // Node click handler
    cy.on('tap', 'node', (evt) => {
      const node = evt.target;
      const nodeData = node.data();
      setSelectedNode({
        id: parseInt(nodeData.id),
        label: nodeData.label,
        category: nodeData.category,
        mood: nodeData.mood,
        importance: nodeData.importance,
        neighbors: cy.getElementById(nodeData.id).connectedEdges().connectedNodes().map(n => parseInt(n.id()))
      });
    });

    // Canvas click handler (deselect)
    cy.on('tap', (evt) => {
      if (evt.target === cy) {
        setSelectedNode(null);
      }
    });

    cyRef.current = cy;

    // Cleanup
    return () => {
      if (cyRef.current) {
        cyRef.current.destroy();
      }
    };
  }, [graphData]);

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-900 to-black flex items-center justify-center">
        <Sidebar />
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-yellow-600 mx-auto mb-4"></div>
            <p className="text-gray-300">Loading memory graph...</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 to-black text-white flex">
      <Sidebar />
      
      <div className="flex-1">
        {/* Header */}
       <div className="bg-black bg-opacity-50 border-b border-yellow-600 border-opacity-30 p-6 flex flex-col items-center text-center">
  <h1 className="text-4xl font-bold text-yellow-600 mb-2">Memory Graph</h1>
  <p className="text-gray-300">
    Visualize semantic relationships between your memories
  </p>
</div>

        {/* Main Content */}
        <div className="flex h-[calc(100vh-160px)]">
          {/* Cytoscape Canvas */}
          <div className="flex-1 relative">
            {error && (
              <div className="absolute top-4 left-4 bg-red-900 border border-red-600 rounded p-4 max-w-sm z-10">
                <p className="text-red-200">{error}</p>
              </div>
            )}
            <div
              ref={containerRef}
              className="w-full h-full bg-gradient-to-br from-gray-800 to-gray-900"
            />
          </div>

          {/* Right Sidebar */}
          <div className="w-80 bg-black bg-opacity-80 border-l border-yellow-600 border-opacity-30 p-6 overflow-y-auto">
            {/* Statistics */}
            <div className="mb-8">
              <h2 className="text-xl font-bold text-yellow-600 mb-4">Graph Statistics</h2>
              {stats && (
                <div className="space-y-3">
                  <div className="bg-gray-900 rounded p-3 border border-yellow-600 border-opacity-20">
                    <p className="text-gray-400 text-sm">Total Memories</p>
                    <p className="text-2xl font-bold text-yellow-600">{stats.total_nodes}</p>
                  </div>
                  <div className="bg-gray-900 rounded p-3 border border-yellow-600 border-opacity-20">
                    <p className="text-gray-400 text-sm">Relationships</p>
                    <p className="text-2xl font-bold text-yellow-600">{stats.total_edges}</p>
                  </div>
                  <div className="bg-gray-900 rounded p-3 border border-yellow-600 border-opacity-20">
                    <p className="text-gray-400 text-sm">Avg Connections</p>
                    <p className="text-2xl font-bold text-yellow-600">{stats.avg_degree}</p>
                  </div>
                  <div className="bg-gray-900 rounded p-3 border border-yellow-600 border-opacity-20">
                    <p className="text-gray-400 text-sm">Graph Density</p>
                    <p className="text-2xl font-bold text-yellow-600">{stats.density}</p>
                  </div>
                </div>
              )}
            </div>

            {/* Legend */}
            <div className="mb-8">
              <h2 className="text-xl font-bold text-yellow-600 mb-4">Legend</h2>
              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-yellow-600 border-2 border-gray-900"></div>
                  <span className="text-gray-300 text-sm">Memory Node</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-yellow-400 border-2 border-gray-900"></div>
                  <span className="text-gray-300 text-sm">Hover State</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-yellow-900 border-2 border-yellow-600"></div>
                  <span className="text-gray-300 text-sm">Selected Node</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="w-8 h-1 bg-gray-600"></div>
                  <span className="text-gray-300 text-sm">Semantic Link</span>
                </div>
              </div>
            </div>

            {/* Selected Node Details */}
            {selectedNode && (
              <div className="mb-8 p-4 bg-gray-900 rounded border border-yellow-600">
                <h2 className="text-xl font-bold text-yellow-600 mb-4">Selected Memory</h2>
                <div className="space-y-3">
                  <div>
                    <p className="text-gray-400 text-xs uppercase tracking-wider mb-1">Title</p>
                    <p className="text-white font-semibold">{selectedNode.label}</p>
                  </div>
                  <div>
                    <p className="text-gray-400 text-xs uppercase tracking-wider mb-1">Category</p>
                    <p className="text-yellow-600">{selectedNode.category}</p>
                  </div>
                  <div>
                    <p className="text-gray-400 text-xs uppercase tracking-wider mb-1">Mood</p>
                    <p className="text-yellow-600">{selectedNode.mood}</p>
                  </div>
                  <div>
                    <p className="text-gray-400 text-xs uppercase tracking-wider mb-1">Importance</p>
                    <div className="flex gap-1">
                      {[...Array(5)].map((_, i) => (
                        <div
                          key={i}
                          className={`w-4 h-4 ${
                            i < selectedNode.importance
                              ? 'bg-yellow-600'
                              : 'bg-gray-700'
                          }`}
                        />
                      ))}
                    </div>
                  </div>
                  <div>
                    <p className="text-gray-400 text-xs uppercase tracking-wider mb-1">
                      Connected Memories
                    </p>
                    <p className="text-yellow-600">{selectedNode.neighbors.length}</p>
                  </div>
                </div>
              </div>
            )}

            {/* Instructions */}
            <div className="p-4 bg-gray-900 rounded border border-yellow-600 border-opacity-30">
              <h3 className="text-sm font-bold text-yellow-600 mb-2">Instructions</h3>
              <ul className="text-xs text-gray-400 space-y-1">
                <li>🖱️ Drag to pan</li>
                <li>🔍 Scroll to zoom</li>
                <li>👆 Click node for details</li>
                <li>🔗 Lines show relationships</li>
                <li>Similar memories auto-connect</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MemoryGraphPage;
