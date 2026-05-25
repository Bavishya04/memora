"""
Memory Relationship Graph Module

Implements adjacency list-based graph for storing semantic relationships
between memories. Uses cosine similarity to determine edges.

Graph Structure:
- Nodes: Memory IDs
- Edges: Semantic relationships (undirected)
- Storage: graph.json (adjacency list format)
"""

import json
import os
from typing import Dict, List, Set, Tuple
import numpy as np

GRAPH_PATH = "graph.json"
SIMILARITY_THRESHOLD = 0.55  # Only create edges for strong semantic matches
MAX_NEIGHBORS = 3  # Each memory connects to at most top 3 similar memories


class MemoryGraph:
    """
    Adjacency list-based semantic memory graph.
    
    Format:
    {
        "1": [3, 5, 7],     # Memory 1 connects to 3, 5, 7
        "3": [1, 2],        # Memory 3 connects to 1, 2
        "5": [1, 8],        # etc.
    }
    """
    
    def __init__(self):
        """Initialize graph from disk or create new"""
        self.graph: Dict[str, Set[str]] = {}
        self.load_from_disk()
    
    def load_from_disk(self) -> None:
        """Load adjacency list from graph.json"""
        try:
            if os.path.exists(GRAPH_PATH):
                with open(GRAPH_PATH, 'r') as f:
                    data = json.load(f)
                    # Convert lists back to sets for efficient operations
                    self.graph = {k: set(v) for k, v in data.items()}
                print(f"[GRAPH] Loaded graph with {len(self.graph)} nodes")
            else:
                self.graph = {}
                print("[GRAPH] Creating new graph")
        except Exception as e:
            print(f"[GRAPH] Error loading graph: {e}")
            self.graph = {}
    
    def save_to_disk(self) -> None:
        """Save adjacency list to graph.json"""
        try:
            # Convert sets to sorted lists for JSON serialization
            graph_data = {k: sorted(list(v)) for k, v in self.graph.items()}
            with open(GRAPH_PATH, 'w') as f:
                json.dump(graph_data, f, indent=2)
            print(f"[GRAPH] Saved graph with {len(self.graph)} nodes")
        except Exception as e:
            print(f"[GRAPH] Error saving graph: {e}")
    
    def add_node(self, memory_id: int) -> None:
        """Add a node to the graph"""
        node_id = str(memory_id)
        if node_id not in self.graph:
            self.graph[node_id] = set()
            print(f"[GRAPH] Added node {memory_id}")
    
    def add_edge(self, memory_id_1: int, memory_id_2: int) -> None:
        """Add undirected edge between two memories"""
        node_1 = str(memory_id_1)
        node_2 = str(memory_id_2)
        
        # Ensure both nodes exist
        if node_1 not in self.graph:
            self.graph[node_1] = set()
        if node_2 not in self.graph:
            self.graph[node_2] = set()
        
        # Add undirected edges
        self.graph[node_1].add(node_2)
        self.graph[node_2].add(node_1)
        
        print(f"[GRAPH] Added edge: {memory_id_1} ↔ {memory_id_2}")
    
    def remove_memory(self, memory_id: int) -> None:
        """Remove a memory node and all its edges"""
        node_id = str(memory_id)
        
        if node_id in self.graph:
            # Remove all edges pointing to this node
            for neighbor_id in list(self.graph[node_id]):
                self.graph[neighbor_id].discard(node_id)
            
            # Remove the node itself
            del self.graph[node_id]
            print(f"[GRAPH] Removed node {memory_id} and all its edges")
    
    def get_neighbors(self, memory_id: int) -> List[int]:
        """Get all neighboring memories (connected nodes)"""
        node_id = str(memory_id)
        if node_id in self.graph:
            return sorted([int(n) for n in self.graph[node_id]])
        return []
    
    def get_nodes(self) -> List[int]:
        """Get all node IDs"""
        return sorted([int(node_id) for node_id in self.graph.keys()])
    
    def get_edges(self) -> List[Tuple[int, int]]:
        """Get all edges as (source, target) tuples"""
        edges = set()
        for node_id, neighbors in self.graph.items():
            for neighbor_id in neighbors:
                # Avoid duplicate edges (undirected graph)
                edge = tuple(sorted([int(node_id), int(neighbor_id)]))
                edges.add(edge)
        return sorted(list(edges))
    
    def build_edges_for_memory(self, memory_id: int, similarities: List[Tuple[int, float]]) -> None:
        """
        Build edges for a new memory based on similarity scores.
        
        Args:
            memory_id: ID of new memory
            similarities: List of (memory_id, similarity_score) tuples sorted by score DESC
        """
        self.add_node(memory_id)
        
        # Filter by threshold and limit to top MAX_NEIGHBORS
        valid_connections = [
            (mid, score) for mid, score in similarities 
            if score > SIMILARITY_THRESHOLD and mid != memory_id
        ][:MAX_NEIGHBORS]
        
        print(f"[GRAPH] Building edges for memory {memory_id}")
        print(f"[GRAPH] Found {len(valid_connections)} semantic matches (threshold={SIMILARITY_THRESHOLD})")
        
        for similar_memory_id, similarity_score in valid_connections:
            self.add_edge(memory_id, similar_memory_id)
            print(f"[GRAPH]   └─ Connected to memory {similar_memory_id} (similarity: {similarity_score:.4f})")
        
        self.save_to_disk()
    
    def get_graph_data(self, all_memories: List) -> Dict:
        """
        Convert adjacency list to nodes and edges format for visualization.
        
        Args:
            all_memories: List of Memory objects from database
        
        Returns:
            Dict with 'nodes' and 'edges' for Cytoscape visualization
        """
        # Create memory lookup for quick access
        memory_map = {m.id: m for m in all_memories}
        
        nodes = []
        for memory_id in self.get_nodes():
            if memory_id in memory_map:
                memory = memory_map[memory_id]
                nodes.append({
                    "id": memory_id,
                    "label": memory.title[:40],  # Truncate long titles
                    "title": memory.title,
                    "category": memory.category,
                    "mood": memory.mood,
                    "importance": memory.importance
                })
        
        edges = []
        for source_id, target_id in self.get_edges():
            edges.append({
                "source": source_id,
                "target": target_id
            })
        
        print(f"[GRAPH] Generated graph data: {len(nodes)} nodes, {len(edges)} edges")
        return {
            "nodes": nodes,
            "edges": edges
        }
    
    def get_connected_component(self, memory_id: int) -> Set[int]:
        """
        BFS to find all memories in the same connected component.
        Useful for contextual search expansion.
        """
        node_id = str(memory_id)
        if node_id not in self.graph:
            return {memory_id}
        
        visited = set()
        queue = [node_id]
        
        while queue:
            current = queue.pop(0)
            if current in visited:
                continue
            
            visited.add(int(current))
            for neighbor in self.graph[current]:
                if neighbor not in visited:
                    queue.append(neighbor)
        
        return visited
    
    def get_graph_stats(self) -> Dict:
        """Get statistics about the graph"""
        nodes = list(self.graph.keys())
        total_nodes = len(nodes)
        total_edges = len(self.get_edges())
        
        # Calculate degree centrality
        degrees = {node: len(neighbors) for node, neighbors in self.graph.items()}
        avg_degree = sum(degrees.values()) / total_nodes if total_nodes > 0 else 0
        max_degree = max(degrees.values()) if degrees else 0
        min_degree = min(degrees.values()) if degrees else 0
        
        return {
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "avg_degree": round(avg_degree, 2),
            "max_degree": max_degree,
            "min_degree": min_degree,
            "density": round(2 * total_edges / (total_nodes * (total_nodes - 1)), 4) if total_nodes > 1 else 0
        }
    
    def rebuild_from_memories(self, all_memories: List, similarity_func) -> None:
        """
        Rebuild graph from all memories using semantic similarity.
        
        Args:
            all_memories: List of Memory objects from database
            similarity_func: Function to calculate cosine similarity between two texts
        
        This function:
        1. Adds all memories as nodes
        2. Calculates similarity between each pair
        3. Creates edges for similarities > SIMILARITY_THRESHOLD
        4. Saves the graph
        """
        print(f"[GRAPH] Rebuilding graph from {len(all_memories)} memories...")
        
        # Clear existing graph
        self.graph = {}
        
        # Add all memories as nodes
        for memory in all_memories:
            self.add_node(memory.id)
        
        print(f"[GRAPH] Added {len(all_memories)} nodes")
        
        # Calculate similarities and create edges
        edge_count = 0
        for i, memory1 in enumerate(all_memories):
            # Get text for memory1
            text1 = f"{memory1.title} {memory1.content}"
            
            # Compare with all subsequent memories (avoid duplicates)
            for memory2 in all_memories[i + 1:]:
                text2 = f"{memory2.title} {memory2.content}"
                
                # Calculate cosine similarity
                similarity = similarity_func(text1, text2)
                
                # Create edge if above threshold
                if similarity > SIMILARITY_THRESHOLD:
                    self.add_edge(memory1.id, memory2.id)
                    edge_count += 1
                    print(f"[GRAPH]   └─ Edge: {memory1.id} ↔ {memory2.id} (similarity: {similarity:.4f})")
        
        print(f"[GRAPH] Created {edge_count} edges")
        
        # Save to disk
        self.save_to_disk()
        
        # Print final stats
        stats = self.get_graph_stats()
        print(f"[GRAPH] Rebuild complete: {stats['total_nodes']} nodes, {stats['total_edges']} edges")


# Global graph instance
_graph_instance = None


def get_graph() -> MemoryGraph:
    """Get or create singleton graph instance"""
    global _graph_instance
    if _graph_instance is None:
        _graph_instance = MemoryGraph()
    return _graph_instance


def initialize_graph() -> None:
    """Initialize graph on server startup"""
    print("[GRAPH] Initializing memory relationship graph...")
    graph = get_graph()
    stats = graph.get_graph_stats()
    print(f"[GRAPH] Graph stats: {stats['total_nodes']} nodes, {stats['total_edges']} edges")


def rebuild_graph(db_session, similarity_func) -> None:
    """
    Rebuild entire graph from all memories in database.
    
    This function:
    1. Loads ALL memories from the database
    2. Groups them by user
    3. For each user, builds semantic relationships
    4. Stores in graph.json
    
    Args:
        db_session: SQLAlchemy database session
        similarity_func: Function to calculate cosine similarity (embeddings.get_cosine_similarity)
    
    Call this on server startup to ensure existing memories are included in graph.
    """
    from models import Memory
    
    print("[GRAPH] Starting complete graph rebuild from database...")
    
    try:
        # Get the global graph instance
        graph_instance = get_graph()
        
        # Load ALL memories from database
        all_memories = db_session.query(Memory).all()
        
        if not all_memories:
            print("[GRAPH] No memories in database, graph will be empty")
            graph_instance.save_to_disk()
            return
        
        print(f"[GRAPH] Found {len(all_memories)} total memories in database")
        
        # Rebuild graph from all memories
        graph_instance.rebuild_from_memories(all_memories, similarity_func)
        
        print("[GRAPH] Graph rebuild from database complete!")
        
    except Exception as e:
        print(f"[GRAPH] ERROR during rebuild: {str(e)}")
        import traceback
        traceback.print_exc()


def rebuild_graph_for_user(db_session, user_id: int, similarity_func) -> None:
    """
    Rebuild graph for a specific user's memories.
    
    Args:
        db_session: SQLAlchemy database session
        user_id: ID of the user
        similarity_func: Function to calculate cosine similarity
    """
    from models import Memory
    
    print(f"[GRAPH] Rebuilding graph for user {user_id}...")
    
    try:
        graph_instance = get_graph()
        
        # Load user's memories
        user_memories = db_session.query(Memory).filter(Memory.user_id == user_id).all()
        
        if not user_memories:
            print(f"[GRAPH] User {user_id} has no memories")
            return
        
        print(f"[GRAPH] Found {len(user_memories)} memories for user {user_id}")
        
        # Rebuild for this user
        graph_instance.rebuild_from_memories(user_memories, similarity_func)
        
        print(f"[GRAPH] Rebuild for user {user_id} complete!")
        
    except Exception as e:
        print(f"[GRAPH] ERROR rebuilding for user {user_id}: {str(e)}")
        import traceback
        traceback.print_exc()

