# Profile service

## Problem

People need a small account surface: sign in, choose how their name appears, keep searches, and share a public profile.

## Users

- Account holder
- Older client that reads the public profile

## Boundary

In: sign-in, display name, saved searches, public profile.
Out: billing, a social graph, and password reset.

## Goals

- An account holder can sign in with email and password.
- An account holder can change the name shown on their profile.
- An account holder can save a search and its filters.
- Anyone can read a public profile.

## Success

The four flows above work for one seeded account, and failed sign-ins are counted.

## Open items

- How many failed sign-ins lock an account, and when it unlocks.
