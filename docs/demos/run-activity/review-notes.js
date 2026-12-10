window.reviewNotes = {
  "title": "Run Activity",
  "featured": [
    {
      "id": "retry",
      "navLabel": "Retry",
      "title": "Retry a failed run on its own row",
      "before": {
        "src": "review-media/retry-before.webp?v=runs1",
        "width": 704,
        "height": 718,
        "alt": "The original Payments sync dialog shows a pink error box, the run ID, start time, duration and status, and a purple Retry run button.",
        "caption": "View opens a dialog with the error, four details the row already shows, and Retry run.",
        "markup": {
          "label": "Retry in a dialog",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                73.5942,
                92.0613
              ],
              "to": [
                90.3396,
                92.0613
              ]
            }
          ],
          "onDark": false
        }
      },
      "after": {
        "src": "review-media/retry-after.webp?v=runs1",
        "width": 736,
        "height": 516,
        "alt": "The Runs list with Payments sync #49177 expanded. Its timeout reason and a dark Retry button sit under the row.",
        "caption": "The newest failed run is open on arrival, with its reason and Retry under it.",
        "markup": {
          "label": "Retry on the row",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                7.8804,
                86.4341
              ],
              "to": [
                21.8518,
                86.4341
              ]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "Payments sync #49177 shows its timeout and Retry in the list. No dialog covers the other runs."
    },
    {
      "id": "receipt",
      "navLabel": "Receipt",
      "title": "Keep the receipt where the retry happened",
      "before": {
        "src": "review-media/receipt-before.webp?v=runs1",
        "width": 780,
        "height": 358,
        "alt": "The original page after a retry. A green toast in the top corner reads Run retried successfully.",
        "caption": "A toast confirms the retry at the top of the page. There is no way to undo it.",
        "markup": {
          "label": "A toast in the corner",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                46.5545,
                27.095
              ],
              "to": [
                91.2816,
                27.095
              ]
            }
          ],
          "onDark": false
        }
      },
      "after": {
        "src": "review-media/receipt-after.webp?v=runs1",
        "width": 780,
        "height": 358,
        "alt": "Payments sync #49177 now reads Queued. Under it are the words Retry queued and an Undo retry button.",
        "caption": "The run reads Queued. Retry queued and Undo retry replace the button.",
        "markup": {
          "label": "Receipt and Undo on the run",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                7.9487,
                80.7263
              ],
              "to": [
                31.9992,
                80.7263
              ]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "Retry queued and Undo retry stay on the run, and its status reads Queued. The toast said the run was retried successfully, then left after three seconds."
    },
    {
      "id": "status",
      "navLabel": "Status",
      "title": "Let the failed runs stand out",
      "before": {
        "src": "review-media/status-before.webp?v=runs1",
        "width": 724,
        "height": 610,
        "alt": "Three original rows. Payments sync is Failed in pink, Webhook relay is Succeeded in green, and each row has a View button.",
        "caption": "Succeeded and Failed are both pills, with a View button on each row.",
        "markup": {
          "label": "A pill on every row",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                76.951,
                44.7541
              ],
              "to": [
                93.922,
                44.7541
              ]
            }
          ],
          "onDark": false
        }
      },
      "after": {
        "src": "review-media/status-after.webp?v=runs1",
        "width": 732,
        "height": 594,
        "alt": "Five rows of the new list. Three Payments sync runs carry an amber Failed label; Webhook relay and Invoice export read Succeeded in plain grey.",
        "caption": "Failed keeps an amber label. Succeeded is quiet text, and only failed runs open.",
        "markup": {
          "label": "Only failures are filled",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                73.4973,
                31.8182
              ],
              "to": [
                90.9836,
                31.8182
              ]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "Five of the twelve newest runs failed. Only those carry a filled label; the seven that succeeded are plain text."
    }
  ],
  "more": [
    {
      "id": "frame",
      "navLabel": "Page frame",
      "title": "Open on the same frame as Overview",
      "before": {
        "src": "review-media/frame-before.webp?v=runs1",
        "width": 780,
        "height": 362,
        "alt": "The top of the original page: a purple Relay mark, a breadcrumb bar, the title Run activity and the line Review workflow runs and retry failures.",
        "caption": "A second bar sits above the title, and the line under it describes the page.",
        "markup": {
          "label": "A slogan under the title",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                3.3333,
                95.3039
              ],
              "to": [
                61.0617,
                95.3039
              ]
            }
          ],
          "onDark": false
        }
      },
      "after": {
        "src": "review-media/frame-after.webp?v=runs1",
        "width": 780,
        "height": 240,
        "alt": "The top of the new page: a dark Relay mark, the title Run activity, the dates November 24 to 30, 2026, and the Last 7 days control.",
        "caption": "The title starts where Overview’s does, with the selected dates under it.",
        "markup": {
          "label": "The dates, as on Overview",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                2.8205,
                92.9167
              ],
              "to": [
                26.5842,
                92.9167
              ]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "Run activity uses the dashboard’s header, title block and date control, so the page no longer shifts when you switch from Overview."
    },
    {
      "id": "figures",
      "navLabel": "Headline figures",
      "title": "Put a second reading under each figure",
      "before": {
        "src": "review-media/figures-before.webp?v=runs1",
        "width": 780,
        "height": 434,
        "alt": "Four original cards in purple, green, pink and orange: Total runs 248, Success rate 96.8%, Failed runs 8, Average duration 1m 30s.",
        "caption": "Four tinted cards. Each caption says again what the figure is.",
        "markup": {
          "label": "Captions restate the label",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                6.6667,
                41.7051
              ],
              "to": [
                35.7036,
                41.7051
              ]
            }
          ],
          "onDark": false
        }
      },
      "after": {
        "src": "review-media/figures-after.webp?v=runs1",
        "width": 780,
        "height": 384,
        "alt": "Four white cards: Total runs 248 with 35.4 per day, Success rate 96.8% with 240 succeeded, Failed runs 8 with 3.2% of runs, Average duration 1m 30s with 5m 41s longest.",
        "caption": "The same four figures on white, each with a number to compare it with.",
        "markup": {
          "label": "A comparison under each",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                5.8974,
                44.0104
              ],
              "to": [
                23.0216,
                44.0104
              ]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "35.4 per day, 240 succeeded and 3.2% of runs sit under the totals, the same lines the dashboard shows for the same week."
    },
    {
      "id": "failed-only",
      "navLabel": "Failed only",
      "title": "See only the failures in one click",
      "before": {
        "src": "review-media/failed-only-before.webp?v=runs1",
        "width": 728,
        "height": 308,
        "alt": "The original list heading: All runs, a search field, and a browser menu that reads All statuses.",
        "caption": "Filtering means opening All statuses and choosing Failed.",
        "markup": {
          "label": "A menu of three statuses",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                4.9451,
                91.2338
              ],
              "to": [
                95.0549,
                91.2338
              ]
            }
          ],
          "onDark": false
        }
      },
      "after": {
        "src": "review-media/failed-only-after.webp?v=runs1",
        "width": 736,
        "height": 616,
        "alt": "The new list heading reads Runs with an 8 failed count, a search field and a pressed Failed only button, above two failed Payments sync runs.",
        "caption": "Failed only is pressed. The list holds the eight failed runs, newest first.",
        "markup": {
          "label": "One toggle and a count",
          "strokes": [
            {
              "kind": "underline",
              "from": [
                72.8176,
                21.5909
              ],
              "to": [
                94.0204,
                21.5909
              ]
            }
          ],
          "onDark": false
        }
      },
      "strategy": "Failed only lists the week’s eight failed runs. The count beside Runs says how many still wait for a retry."
    }
  ]
};
