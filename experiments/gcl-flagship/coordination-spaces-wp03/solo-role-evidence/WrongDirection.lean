import Lean
set_option warningAsError true
set_option maxHeartbeats 100000
theorem erdos4_tail_transfer {α : Type} [LE α] [LT α]
    (scale gap : Nat → α) (q : Nat → Nat) (T : Nat)
    (htrans : ∀ {a b c : α}, a ≤ b → b < c → a < c)
    (hmono : ∀ a b : Nat, T ≤ a → a ≤ b → scale a ≤ scale b)
    (hq : ∀ n : Nat, q n ≤ n)
    (hsource : ∀ N : Nat, ∃ n : Nat, N ≤ n ∧ scale (q n) < gap n) :
    ∀ N : Nat, ∃ n : Nat, N ≤ n ∧ scale n < gap n :=
by
  intro N
  obtain ⟨n, hn, hngap⟩ := hsource (max N T)
  refine ⟨n, Nat.le_trans (Nat.le_max_left N T) hn, ?_⟩
  exact htrans
    (hmono n (q n) (Nat.le_trans (Nat.le_max_right N T) hn) (hq n))
    hngap
#check erdos4_tail_transfer
#print axioms erdos4_tail_transfer
