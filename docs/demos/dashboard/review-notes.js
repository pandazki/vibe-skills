window.reviewNotes = {
  "title": "Dashboard",
  "featured": [
    {
      "id": "date-range",
      "title": "Open the date range",
      "before": {
        "src": "review-media/date-range-before.webp?v=theme4",
        "width": 468,
        "height": 240,
        "alt": "The original native date menu is open with Last 7 days selected and Last 30 days below.",
        "caption": "The original opens the system menu for Last 7 days.",
        "markup": {
          "label": "Last 7 days in the native menu",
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
        "alt": "The light date menu is open with Last 7 days selected, its November 24–30 dates, and a Last 30 days option.",
        "caption": "The same Last 7 days choice opens on the light dashboard, with actual dates under each option.",
        "markup": {
          "label": "Last 7 days, with its dates",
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
      "strategy": "Bring the open selector onto the light dashboard. Keep both periods and add their dates so the choice is clear before selection."
    },
    {
      "id": "triage",
      "title": "Resolve Payments in its incident",
      "before": {
        "src": "review-media/triage-before.webp?v=theme4",
        "width": 704,
        "height": 726,
        "alt": "The original Payments sync dialog shows Mina, five affected runs, the timeout cause, and a purple Resolve button.",
        "caption": "Resolve is purple in the original Payments dialog, below the cause, owner and impact.",
        "markup": {
          "label": "Resolve Payments",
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
        "caption": "The same Resolve action uses a charcoal button inside the expanded Payments incident.",
        "markup": {
          "label": "Resolve Payments",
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
      "strategy": "Keep the cause, owner, impact and Resolve action together. Use one action treatment across the refreshed dashboard."
    },
    {
      "id": "headline-figures",
      "title": "Keep the four headline figures together",
      "before": {
        "src": "review-media/headline-figures-before.webp",
        "width": 756,
        "height": 634,
        "alt": "Four colored cards group 248 total runs, a 96.8 percent success rate, 8 failed runs and 2 open incidents.",
        "caption": "The original already makes all four figures easy to compare in colored cards.",
        "markup": {
          "label": "Compare the same four figures",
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
        "alt": "Four metric cards on the light dashboard show 248 total runs, 96.8 percent success, 8 failed runs and 2 live open incidents.",
        "caption": "The light dashboard keeps all four readings together: 248 runs, 96.8% success, 8 failed runs and 2 live open incidents.",
        "markup": {
          "label": "Read the same four figures",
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
      "strategy": "affectUI Metrics Dashboard keeps headline KPIs together for comparison. Preserve the original's clear group at the top and label Relay's period figures separately from live open incidents."
    }
  ],
  "more": [
    {
      "id": "next-incident",
      "title": "Fold the resolved incident back into the queue",
      "before": {
        "src": "review-media/next-incident-before.webp",
        "width": 724,
        "height": 730,
        "alt": "After resolution, the Payments sync dialog stays open with a Resolved badge, two activity entries and a close button.",
        "caption": "Payments stays open in its resolved dialog. Reaching Search indexing takes a close and another View.",
        "markup": {
          "label": "Payments fills the dialog",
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
        "caption": "Payments folds to its resolved summary. Search indexing opens below with Theo, three affected runs and its actions.",
        "markup": {
          "label": "Payments folds to its summary",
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
      "strategy": "Advance to the next open case after confirmation. Keep the finished row available for activity and undo."
    },
    {
      "id": "failure-breakdown",
      "title": "Trace eight failures to two workflows",
      "before": {
        "src": "review-media/failure-breakdown-before.webp",
        "width": 604,
        "height": 570,
        "alt": "A Run outcomes donut shows a 96.8 percent success rate. Its legend lists 240 successful runs and 8 failed runs.",
        "caption": "The donut centers the 96.8% success rate. Its legend gives one total for failures.",
        "markup": {
          "label": "Eight, all lumped together",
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
        "caption": "The same eight failures split into five for Payments sync and three for Search indexing.",
        "markup": {
          "label": "Name the workflow and its count",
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
      "strategy": "Rank workflows by failed runs in the selected period. Print each count beside its name so a bar never has to carry the number alone."
    },
    {
      "id": "daily-volume",
      "title": "Label each day’s run count",
      "before": {
        "src": "review-media/daily-volume-before.webp",
        "width": 712,
        "height": 364,
        "alt": "A smoothed line connects seven daily points against a vertical scale from zero to fifty, with four dates labeled.",
        "caption": "The curve shows the weekly pattern. An exact count takes a lookup in Daily totals.",
        "markup": {
          "label": "Guess the last count",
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
        "caption": "Each daily point carries its count in the refreshed chart. November 30 has 43 runs.",
        "markup": {
          "label": "Print the daily count",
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
      "strategy": "Label each daily point with its count in the weekly view."
    }
  ]
};
