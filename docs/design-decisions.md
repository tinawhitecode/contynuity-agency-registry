# Design decisions

Why this registry looks the way it does, and what it refuses to do.

## 1. Organized by function, not by agency

A directory organized by agency answers the question "who is HRA?" That is not the question anyone has. The question is "my inspection was never scheduled, who handles that?"

So each entry leads with the **function** and names the responsible channel second. A person should never have to know the internal difference between an HRA processing unit, a DHS housing specialist and a contracted service provider in order to get an answer.

## 2. The problem vocabulary comes from the agency, not from us

The eight problem categories in `problem_categories` are derived from HRA's own published inquiry taxonomy rather than invented, so that the language a person uses maps onto a category the receiving office already recognises. Inventing a parallel vocabulary would have made routing harder, not easier.

## 3. `registry_id` is stable and never reused

`CON-008` means one thing forever. If a connection is withdrawn, the entry is marked and kept, not deleted and renumbered. Anything that cites a registry id has to remain able to resolve it.

## 4. Two verification levels, and no third one

`published_source_verified` means the function and channel appear in a cited official source. It does **not** mean the channel has been tested, that it answers, or that it answers quickly.

There is deliberately no level that implies operational testing, because none has happened. When a channel is tested, the result belongs in the record as an observation, not as a promotion of a registry entry.

## 5. What is absent is recorded as absent

`maintenance.known_gaps` names the missing pieces rather than leaving them to be discovered. `source_refs` requires at least one citation. A `null` URL means no stable public URL is recorded yet — which is different from "there is no channel," and the schema keeps the distinction.

## 6. No personal data, in any field

There is no field for a name, an address, a case number or a date of birth. The registry describes administrative functions; it does not describe people. This is a structural choice, not a policy statement — the format cannot hold the data even by accident.

Per-record references (`pseudonymous_actor_ref` in the event schema) point at a permission store rather than containing an identity, so a record can be shared without sharing a person.

## 7. Routing, never determination

The registry names where to go. It does not say what anyone is entitled to, whether a dispute will succeed, or what a reference number means. `follow_up_procedure` records what happens after contact; it does not assert that contact produces a resolution.

This distinction is the reason the companion event format has a `verification` block with a `disputed` status. Two records that disagree are both preserved. Neither is overwritten by the other, and neither is presented as the truth.

## 8. The attribution question this deliberately leaves open

A landlord-facing view that exposed payment disputes in a searchable or rankable form could function as a screening signal, which is why the event schema's `permissions.visibility` is per-event and revocable rather than per-account. Any consumer of this registry building a landlord-facing surface should treat that as a design constraint requiring fair-housing review before launch. This repository does not build that surface; it states the constraint for whoever does.

## 9. Licensing split

Data and documentation under CC BY 4.0 so that other organizations and civic technologists can use the routing information without adopting a platform. Schema under Apache 2.0 so it can be implemented in commercial and public-sector software alike. If the value of the registry depended on others not having it, it would not be worth publishing.
