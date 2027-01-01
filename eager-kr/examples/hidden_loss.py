"""Two current holds diverge after a common addition."""

from eager_kr import Combined

complete = Combined.from_pairs([("A", "00"), ("A", "11")])
last_only = Combined.from_pairs([("A", "11")])
addition = Combined.from_pairs([("B", "11")])
print("Before", complete.answers, last_only.answers)
assert complete.answers == last_only.answers == (None, None)
print("After", complete.merge(addition).answers, last_only.merge(addition).answers)
assert complete.merge(addition).answers == (None, None)
assert last_only.merge(addition).answers == ("1", "11")
# An unresolved brace choice can leave the alignment decision intact.
partial = Combined.from_pairs([("A", "00"), ("B", "01")])
assert partial.answers == ("0", None)
print("Alignment alone", partial.answers)
