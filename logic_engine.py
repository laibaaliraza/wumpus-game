import itertools

class LogicEngine:
    def __init__(self):
        self.kb = [] 

    def tell(self, clause):
        # Convert to frozenset for efficient storage and comparison
        c = frozenset(clause)
        if c not in self.kb:
            self.kb.append(c)

    def resolve(self, ci, cj):
        resolvents = []
        for di in ci:
            for dj in cj:
                # Check for contradiction: P and (NOT, P)
                if (isinstance(di, tuple) and di[0] == 'NOT' and di[1] == dj) or \
                   (isinstance(dj, tuple) and dj[0] == 'NOT' and dj[1] == di):
                    new_clause = set(ci - {di}) | set(cj - {dj})
                    resolvents.append(frozenset(new_clause))
        return resolvents

    def ask_is_safe(self, r, c):
        # Refutation: Assume the square is NOT safe and look for contradiction
        test_kb = list(self.kb)
        test_kb.append(frozenset([('P', (r, c)), ('W', (r, c))]))
        
        steps = 0
        for _ in range(10):
            new = set()
            pairs = list(itertools.combinations(range(len(test_kb)), 2))
            for i, j in pairs:
                steps += 1
                for res in self.resolve(test_kb[i], test_kb[j]):
                    if not res: return True, steps # Empty set found = Safe
                    new.add(res)
            if not new or all(n in test_kb for n in new): break
            for n in new:
                if n not in test_kb: test_kb.append(n)
            if len(test_kb) > 60: break # Performance cap
        return False, steps

    def get_logs(self):
        # Returns formatted strings of the current knowledge base
        return [str(list(c)) for c in self.kb[-6:]]