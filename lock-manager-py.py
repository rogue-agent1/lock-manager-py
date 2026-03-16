#!/usr/bin/env python3
"""Two-Phase Locking (2PL) lock manager with deadlock detection."""
import sys
from collections import defaultdict

class LockManager:
    def __init__(self):
        self.locks={};self.wait_for=defaultdict(set)
    def acquire(self,txn,resource,mode='S'):
        if resource not in self.locks:
            self.locks[resource]={(txn,mode)};return True
        holders=self.locks[resource]
        # Compatible?
        if mode=='S' and all(m=='S' for _,m in holders):
            holders.add((txn,mode));return True
        if any(t==txn for t,_ in holders):
            if mode=='X':
                # Upgrade: only if sole holder
                if len(holders)==1 and list(holders)[0][0]==txn:
                    self.locks[resource]={(txn,'X')};return True
            else:return True
        # Conflict — record wait
        for t,_ in holders:
            if t!=txn:self.wait_for[txn].add(t)
        if self._has_cycle(txn):
            self.wait_for[txn]=set();return False  # deadlock!
        return False
    def release(self,txn,resource=None):
        if resource:
            if resource in self.locks:
                self.locks[resource]={h for h in self.locks[resource] if h[0]!=txn}
                if not self.locks[resource]:del self.locks[resource]
        else:
            for r in list(self.locks.keys()):
                self.locks[r]={h for h in self.locks[r] if h[0]!=txn}
                if not self.locks[r]:del self.locks[r]
        self.wait_for.pop(txn,None)
    def _has_cycle(self,start):
        visited=set();stack=[start]
        while stack:
            node=stack.pop()
            if node in visited:return True
            visited.add(node)
            stack.extend(self.wait_for.get(node,set()))
        return False

def main():
    if len(sys.argv)>1 and sys.argv[1]=="--test":
        lm=LockManager()
        assert lm.acquire("T1","A","S")
        assert lm.acquire("T2","A","S")  # shared compatible
        assert not lm.acquire("T3","A","X")  # blocked
        lm.release("T1","A");lm.release("T2","A")
        assert lm.acquire("T3","A","X")  # now ok
        lm.release("T3")
        # Deadlock detection
        lm2=LockManager()
        lm2.acquire("T1","X","X")
        lm2.acquire("T2","Y","X")
        lm2.wait_for["T1"].add("T2")  # T1 waits for T2
        lm2.wait_for["T2"].add("T1")  # T2 waits for T1
        assert lm2._has_cycle("T1")  # deadlock!
        print("All tests passed!")
    else:
        lm=LockManager()
        print(f"Acquire S: {lm.acquire('T1','key','S')}")
        print(f"Acquire S: {lm.acquire('T2','key','S')}")
        print(f"Acquire X: {lm.acquire('T3','key','X')}")
if __name__=="__main__":main()
