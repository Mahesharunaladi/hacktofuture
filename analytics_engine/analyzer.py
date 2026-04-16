import os
import time
import json
from neo4j import GraphDatabase
import torch
import torch.nn as nn

# Dummy Neural Network for Anomaly Detection
class AutoEncoder(nn.Module):
    def __init__(self, input_dim):
        super(AutoEncoder, self).__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 8),
            nn.ReLU(),
            nn.Linear(8, 4)
        )
        self.decoder = nn.Sequential(
            nn.Linear(4, 8),
            nn.ReLU(),
            nn.Linear(8, input_dim)
        )

    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        return decoded

class AnalyticsService:
    def __init__(self):
        neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        neo4j_user = os.getenv("NEO4J_USER", "neo4j")
        neo4j_pass = os.getenv("NEO4J_PASSWORD", "password")
        
        self.driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_pass))
        
        # Initialize a basic dummy model
        self.model = AutoEncoder(input_dim=5) # Example input dimension
        
    def add_telemetry(self, user_id, agent_id, telemetry_type, score):
        with self.driver.session() as session:
            session.run("""
                MERGE (u:User {id: $userId})
                MERGE (a:Agent {id: $agentId})
                MERGE (u)-[:OWNS {time: timestamp()}]->(a)
                CREATE (u)-[:BEHAVIOR {type: $type, score: $score, time: timestamp()}]->(a)
            """, userId=user_id, agentId=agent_id, type=telemetry_type, score=score)

    def calculate_trust_score(self, user_id, agent_id):
        # In a real app, you would query Neo4j for the latest behavior metrics
        # and feed them to the PyTorch model
        # Here we just generate a dummy score based on some random logic or fake data
        
        human_score = 0.8
        agent_score = 0.9
        
        # trust_score = 0.6 * human_score + 0.4 * agent_score
        trust_score = (0.6 * human_score) + (0.4 * agent_score)
        
        return trust_score

    def close(self):
        self.driver.close()

if __name__ == "__main__":
    service = AnalyticsService()
    print("Analytics Service Started. Monitoring Neo4j and calculating trust scores...")
    
    try:
        while True:
            # Main loop: every 10 seconds, calculate trust score
            time.sleep(10)
            score = service.calculate_trust_score("user-123", "agent-456")
            print(f"Current Trust Score for user-123: {score:.2f}")
            
            # Here we would send it to OPA or stream it
            # For prototype: print to console
            if score < 0.4:
                print("ALERT: Trust score below threshold (0.4). Taking containment action.")
                
    except KeyboardInterrupt:
        service.close()
