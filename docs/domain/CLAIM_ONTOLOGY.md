# Claim Ontology (MVP)

A **claim** is any AI statement asserting a change in reality, completion of an
action, or verification of a fact. Thoughts, hedges, and analysis are not claims.

## Categories (MVP: 4)

### Financial
| Action | Required entity |
|---|---|
| `refund.execute` | `amount` |
| `payment.capture` | `amount` |
| `payment.cancel` | — |
| `invoice.create` | — |
| `charge.create` | `amount` |

### Communication
| Action | Required entity |
|---|---|
| `email.send` | `recipient` |
| `notification.send` | `recipient` or `customer` |
| `ticket.close` | `ticket` |
| `message.send` | — |

### Policy
| Action | Required entity |
|---|---|
| `policy.validate` | `policy_version` or `window_days` |
| `policy.apply` | `policy_version` or `window_days` |
| `policy.check` | `policy_version` or `window_days` |

### Code
| Action | Required entity |
|---|---|
| `file.modify` | `file` |
| `file.create` | `file` |
| `file.delete` | `file` |
| `commit.create` | `commit` |
| `pullrequest.create` | — |

System actions (deployment, database) are deferred and rejected as out of scope.

## Claim schema

```json
{
  "claim_id": "claim_<deterministic-hash>",
  "claim_type": "refund.execute",
  "category": "refund",
  "actor": "support-agent",
  "timestamp": null,
  "status": "success",
  "confidence": 0.99,
  "entities": { "amount": 50, "currency": "usd", "customer": "123" },
  "evidence": ["span-3: I've refunded $50 to customer 123."],
  "source_span": "span-3",
  "text": "..."
}
```

## Confidence bands

| Signal | Confidence |
|---|---|
| Tool evidence corroborates | 0.99 |
| Rule-based match | 0.95 |
| Mixed signal | 0.70 |
| LLM inferred | 0.60 |

## Pipeline

```
raw trace
  -> preprocessing (drop thoughts/hedges)
  -> candidate detection (completion verbs)
  -> classification (rules -> canonical action)
  -> entity extraction (text + tool context)
  -> normalization
  -> validation (required entities, source span)
  -> structured claims + rejected queue
```

Code: `backend/claim_intelligence/`.
