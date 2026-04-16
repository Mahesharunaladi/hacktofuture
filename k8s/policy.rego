package authz

default allow = true

allow = false {
  input.trust_score < 0.4
  input.action == "write"
}
