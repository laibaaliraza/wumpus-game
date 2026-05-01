from flask import Flask, jsonify, request
from flask_cors import CORS
import random
from logic_engine import LogicEngine

app = Flask(__name__)
CORS(app)

class WumpusWorld:
    def __init__(self, size):
        self.size = size
        # Hazards initialization
        self.wumpus = (random.randint(0, size-1), random.randint(1, size-1))
        while self.wumpus == (0,0): self.wumpus = (random.randint(0, size-1), random.randint(1, size-1))
        
        self.gold = (random.randint(0, size-1), random.randint(1, size-1))
        while self.gold == (0,0) or self.gold == self.wumpus:
            self.gold = (random.randint(0, size-1), random.randint(1, size-1))
        
        self.pits = [(r, c) for r in range(size) for c in range(size) 
                     if (r,c) != (0,0) and (r,c) != self.gold and random.random() < 0.15]
        
        self.kb = LogicEngine()
        # Initial safety knowledge
        self.kb.tell([('NOT', ('P', (0, 0)))])
        self.kb.tell([('NOT', ('W', (0, 0)))])

    def get_percepts(self):
        data = {}
        for r in range(self.size):
            for c in range(self.size):
                p = []
                for dr, dc in [(0,1),(0,-1),(1,0),(-1,0)]:
                    nr, nc = r+dr, c+dc
                    if 0 <= nr < self.size and 0 <= nc < self.size:
                        if (nr, nc) == self.wumpus: p.append("Stench")
                        if (nr, nc) in self.pits: p.append("Breeze")
                data[f"{r}-{c}"] = list(set(p))
        return data

    def update_logic(self, r, c):
        # Get percepts at player location and tell KB
        percs = []
        for dr, dc in [(0,1),(0,-1),(1,0),(-1,0)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < self.size and 0 <= nc < self.size:
                if (nr, nc) == self.wumpus: percs.append("Stench")
                if (nr, nc) in self.pits: percs.append("Breeze")
        
        adj = [(r+dr, c+dc) for dr, dc in [(0,1),(0,-1),(1,0),(-1,0)] 
               if 0 <= r+dr < self.size and 0 <= c+dc < self.size]
        
        if "Breeze" not in percs:
            for ar, ac in adj: self.kb.tell([('NOT', ('P', (ar, ac)))])
        if "Stench" not in percs:
            for ar, ac in adj: self.kb.tell([('NOT', ('W', (ar, ac)))])

game = None

@app.route('/init', methods=['POST'])
def init():
    global game
    size = int(request.json.get('size', 4))
    game = WumpusWorld(size)
    return jsonify({
        "wumpus": game.wumpus, "gold": game.gold, "pits": game.pits, "percepts": game.get_percepts()
    })

@app.route('/check_logic', methods=['POST'])
def check():
    r, c = request.json['r'], request.json['c']
    game.update_logic(r, c)
    safe, steps = game.kb.ask_is_safe(r, c)
    return jsonify({"steps": steps, "safe": safe, "logs": game.kb.get_logs()})

if __name__ == '__main__':
    app.run(port=5000, debug=True)