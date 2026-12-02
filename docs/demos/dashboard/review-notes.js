window.reviewNotes = {
  "title": "Dashboard",
  "featured": [
    {
      "id": "date-range",
      "navLabel": "Date range",
      "title": "See the dates before choosing a range",
      "before": {
        "src": "review-media/date-range-before.webp?v=theme4",
        "width": 468,
        "height": 240,
        "alt": "The original native date menu is open with Last 7 days selected and Last 30 days below.",
        "caption": "The open menu names each period without showing its dates.",
        "markup": {
          "label": "Relative periods only",
          "strokes": [
            {
              "kind": "underline",
              "from": [48.2906, 59.1667],
              "to": [76.9231, 59.1667]
            }
          ],
          "onDark": true
        }
      },
      "after": {
        "src": "review-media/date-range-after.webp?v=light5",
        "width": 484,
        "height": 354,
        "alt": "The open date menu shows Last 7 days with November 24–30, 2026 and a check mark, followed by Last 30 days with November 1–30, 2026.",
        "caption": "Both choices include their dates; a check marks the current range.",
        "markup": {
          "label": "Dates under each choice",
          "strokes": [
            {
              "kind": "underline",
              "from": [10.9504, 46.6102],
              "to": [40.0826, 46.6102]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "Keep the familiar period choices and show the dates beneath each, so readers know which days they are about to compare."
    },
    {
      "id": "triage",
      "navLabel": "Incident actions",
      "title": "Resolve an incident inside the queue",
      "before": {
        "src": "review-media/triage-before.webp?v=theme4",
        "width": 704,
        "height": 726,
        "alt": "The original Payments sync dialog shows Mina, five affected runs, the timeout cause, and a purple Resolve button.",
        "caption": "Payments opens in a dialog with its cause, owner, affected runs and actions.",
        "markup": {
          "label": "Resolve in a dialog",
          "strokes": [
            {
              "kind": "underline",
              "from": [42.445, 91.9249],
              "to": [56.5297, 91.9249]
            }
          ]
        }
      },
      "after": {
        "src": "review-media/triage-after.webp?v=light5",
        "width": 756,
        "height": 438,
        "alt": "Payments sync is expanded in the queue with its timeout cause, Mina, five affected runs and a charcoal Resolve action.",
        "caption": "Payments expands in the queue, with Resolve beside the cause and the other actions.",
        "markup": {
          "label": "Resolve in the queue",
          "strokes": [
            {
              "kind": "underline",
              "from": [14.2857, 84.482],
              "to": [26.3393, 84.482]
            }
          ],
          "onDark": true
        }
      },
      "strategy": "Keep the cause, owner and impact together as before, and bring the actions into the queue so readers retain their place."
    },
    {
      "id": "headline-figures",
      "navLabel": "Headline figures",
      "title": "Keep the totals together and mark live incidents",
      "before": {
        "src": "review-media/headline-figures-before.webp",
        "width": 756,
        "height": 634,
        "alt": "Four colored cards group 248 total runs, a 96.8 percent success rate, 8 failed runs and 2 open incidents.",
        "caption": "The original already groups all four headline figures for comparison.",
        "markup": {
          "label": "Four figures together",
          "strokes": [
            {
              "kind": "underline",
              "from": [5.5556, 52.6814],
              "to": [17.4603, 52.6814]
            },
            {
              "kind": "underline",
              "from": [54.8942, 52.6814],
              "to": [74.6032, 52.6814]
            },
            {
              "kind": "underline",
              "from": [5.5556, 86.4353],
              "to": [9.3915, 86.4353]
            },
            {
              "kind": "underline",
              "from": [54.8942, 86.2776],
              "to": [58.4656, 86.2776]
            }
          ]
        }
      },
      "after": {
        "src": "review-media/headline-figures-after.webp?v=light5",
        "width": 756,
        "height": 500,
        "alt": "Four cards show 248 total runs, 96.8 percent success, 8 failed runs and 2 open incidents. November 24–30, 2026 appears above; the incident card is marked Live.",
        "caption": "The period appears above the cards; Live marks the current incident count.",
        "markup": {
          "label": "The same four readings",
          "strokes": [
            {
              "kind": "underline",
              "from": [5.0265, 48.4],
              "to": [16.5344, 48.4]
            },
            {
              "kind": "underline",
              "from": [54.3651, 48.4],
              "to": [73.0159, 48.4]
            },
            {
              "kind": "underline",
              "from": [4.7619, 85.6],
              "to": [8.5979, 85.6]
            },
            {
              "kind": "underline",
              "from": [54.4974, 85.4],
              "to": [57.8042, 85.4]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "Preserve the original four-card group and distinguish the selected period from the live incident count."
    }
  ],
  "more": [
    {
      "id": "next-incident",
      "navLabel": "Next incident",
      "title": "Move straight to the next open incident",
      "before": {
        "src": "review-media/next-incident-before.webp",
        "width": 724,
        "height": 730,
        "alt": "After resolution, the Payments sync dialog stays open with a Resolved badge, two activity entries and a close button.",
        "caption": "The resolved Payments dialog stays open, with its activity history.",
        "markup": {
          "label": "Finished case stays open",
          "strokes": [
            {
              "kind": "underline",
              "from": [8.15, 15.34],
              "to": [49.03, 15.34]
            }
          ]
        }
      },
      "after": {
        "src": "review-media/next-incident-after.webp?v=light5",
        "width": 756,
        "height": 558,
        "alt": "A Resolved status sits beside Payments sync. Below it, Search indexing opens with Theo's name, three affected runs, its cause and actions.",
        "caption": "Payments collapses to a resolved summary as Search indexing opens below.",
        "markup": {
          "label": "Finished case folds away",
          "strokes": [
            {
              "kind": "underline",
              "from": [5.0265, 27.4194],
              "to": [30.9524, 27.4194]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "After resolution, open the next case and retain a summary of the finished one so readers can continue through the queue."
    },
    {
      "id": "failure-breakdown",
      "navLabel": "Failure breakdown",
      "title": "See which workflows account for eight failures",
      "before": {
        "src": "review-media/failure-breakdown-before.webp",
        "width": 604,
        "height": 570,
        "alt": "A Run outcomes donut shows a 96.8 percent success rate. Its legend lists 240 successful runs and 8 failed runs.",
        "caption": "The donut emphasizes success and reports eight failures as a single total.",
        "markup": {
          "label": "One failure total",
          "strokes": [
            {
              "kind": "underline",
              "from": [64.6, 87.5],
              "to": [79.3, 87.5]
            }
          ]
        }
      },
      "after": {
        "src": "review-media/failure-breakdown-after.webp?v=light5",
        "width": 624,
        "height": 556,
        "alt": "Two horizontal bars show five failed runs for Payments sync and three for Search indexing in the last seven days.",
        "caption": "Payments accounts for five failures; Search indexing accounts for three.",
        "markup": {
          "label": "Failures by workflow",
          "strokes": [
            {
              "kind": "underline",
              "from": [6.7308, 57.9137],
              "to": [37.0192, 57.9137]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "Break the failure total down by workflow, with names and counts that point readers toward the cases to investigate."
    },
    {
      "id": "daily-volume",
      "navLabel": "Daily volume",
      "title": "Read each day’s count on the chart",
      "before": {
        "src": "review-media/daily-volume-before.webp",
        "width": 712,
        "height": 364,
        "alt": "A smoothed line connects seven daily points against a vertical scale from zero to fifty, with four dates labeled.",
        "caption": "The curve shows the weekly pattern; exact counts are in Daily totals.",
        "markup": {
          "label": "Estimate from the scale",
          "strokes": [
            {
              "kind": "arrow",
              "from": [96.8, 11.5],
              "to": [93.5, 17.9]
            }
          ]
        }
      },
      "after": {
        "src": "review-media/daily-volume-after.webp?v=light5",
        "width": 756,
        "height": 214,
        "alt": "Seven daily points on a line are labeled 28, 34, 31, 40, 38, 34 and 43 for November 24 through 30.",
        "caption": "Each date and count appears on the chart, including 43 runs on November 30.",
        "markup": {
          "label": "43 runs, printed here",
          "strokes": [
            {
              "kind": "underline",
              "from": [90.3439, 16.3551],
              "to": [93.5185, 16.3551]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "Keep the weekly pattern visible and label every point so exact counts no longer require a separate table."
    }
  ]
};
