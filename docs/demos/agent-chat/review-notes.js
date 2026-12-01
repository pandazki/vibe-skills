window.reviewNotes = {
  title: "Agent Chat",
  featured: [
    {
      id: "composer",
      title: "Remove the repeated “Ready to send”",
      before: {
        src: "review-media/composer-before.webp",
        width: 780,
        height: 432,
        alt: "A message draft, the Rollout checklist PDF card, and the Attach and Send buttons occupy three rows. Ready to send appears twice.",
        caption: "The queued PDF gets a card of its own. “Ready to send” appears on the card and below the composer.",
        markup: {
          label: "Why say ready twice?",
          strokes: [
            { kind: "underline", from: [19, 56.5], to: [37.7, 56.5] },
            { kind: "underline", from: [3.8, 96.8], to: [22.6, 96.8] }
          ]
        }
      },
      after: {
        src: "review-media/composer-after.webp",
        width: 780,
        height: 226,
        alt: "A removable Rollout checklist PDF chip appears above one row containing the paperclip, the same message draft and the Send arrow.",
        caption: "The filename stays visible above a single row for attaching, typing and sending.",
        markup: {
          label: "Keep just the filename",
          strokes: [{ kind: "underline", from: [15.9, 37.2], to: [44, 37.2] }]
        }
      },
      strategy: "The file chip shows what will go out. Put Attach, the draft and Send on one line to free up space for the conversation."
    },
    {
      id: "handoff-edit",
      title: "Change a deadline in the handoff",
      before: {
        src: "review-media/handoff-edit-before.webp",
        width: 684,
        height: 530,
        alt: "The original reply gives Alex a 10 AM deadline. A later message from the user asks to move it to Friday at 2 PM.",
        caption: "The correction becomes another message. Friday at 10 AM is still in the original reply.",
        markup: {
          label: "Correction stuck in chat",
          strokes: [{ kind: "underline", from: [67.5, 91.3], to: [83.3, 91.3] }]
        }
      },
      after: {
        src: "review-media/handoff-edit-after.webp",
        width: 716,
        height: 400,
        alt: "In the editable handoff table, the focused Due cell for Alex’s rollout decision reads Fri 2 PM.",
        caption: "Alex’s revised time occupies the Due cell beside his name and rollout decision.",
        markup: {
          label: "Edit the due cell",
          strokes: [{ kind: "underline", from: [71.6, 78.5], to: [85.1, 78.5] }]
        }
      },
      strategy: "Open the handoff from the reply and edit the field on the page. Copy and Download use that revised document."
    },
    {
      id: "citation",
      title: "Check the source without moving the reply",
      before: {
        src: "review-media/citation-before.webp",
        width: 652,
        height: 292,
        alt: "The expanded Launch brief PDF card has a Page 4 label above the excerpt inside the card.",
        caption: "Opening the PDF citation adds the excerpt to the body of the message.",
        markup: {
          label: "Quote stretches the reply",
          strokes: [{ kind: "underline", from: [7.8, 84.9], to: [46.5, 84.9] }]
        }
      },
      after: {
        src: "review-media/citation-after.webp",
        width: 744,
        height: 304,
        alt: "Beside QA has signed off, the Launch brief page 4 link opens a floating excerpt quoting both deadlines.",
        caption: "The page reference sits beside QA status and opens the same excerpt in a popover.",
        markup: {
          label: "Open the quote here",
          strokes: [{ kind: "underline", from: [85.5, 24.7], to: [91, 24.7] }]
        }
      },
      strategy: "Anchor the quote to its page reference so readers can verify the wording and return to the same spot."
    }
  ],
  more: [
    {
      id: "thread-header",
      title: "Let the thread title stand alone",
      before: {
        src: "review-media/thread-header-before.webp",
        width: 780,
        height: 130,
        alt: "The mobile chat header shows Friday handoff above Relay assistant, with a purple Assistant online pill at the far right.",
        caption: "The thread title shares the header with “Relay assistant” and a fixed “Assistant online” badge.",
        markup: {
          label: "Two lines for identity",
          strokes: [{ kind: "underline", from: [14.9, 82.3], to: [36.2, 82.3] }]
        }
      },
      after: {
        src: "review-media/thread-header-after.webp",
        width: 780,
        height: 108,
        alt: "The mobile chat header shows the conversations menu and Friday handoff on a single line.",
        caption: "Friday handoff names the thread in one line beside the conversations menu.",
        markup: {
          label: "Name the thread once",
          strokes: [{ kind: "underline", from: [14.6, 71.3], to: [38.7, 71.3] }]
        }
      },
      strategy: "Reserve the header for orientation. Readers can see which conversation is open and where to switch."
    },
    {
      id: "deadlines",
      title: "Put the deadlines beside the decisions",
      before: {
        src: "review-media/deadlines-before.webp",
        width: 680,
        height: 330,
        alt: "Two bullets say Priya must approve the release notes by Thursday at 3 PM and Alex must confirm the rollout window by Friday at 10 AM.",
        caption: "Each bullet starts with the topic. You have to read to the end to find the deadline.",
        markup: {
          label: "Time buried in prose",
          strokes: [{ kind: "underline", from: [29, 63.9], to: [52.5, 63.9] }]
        }
      },
      after: {
        src: "review-media/deadlines-after.webp",
        width: 732,
        height: 384,
        alt: "Thursday at 3 PM lines up with Approve release notes and Priya. Friday at 10 AM lines up with Confirm the rollout window and Alex.",
        caption: "Thursday and Friday share a column. Each time lines up with one action and its owner.",
        markup: {
          label: "Give time a column",
          strokes: [{ kind: "underline", from: [2.7, 53.1], to: [12.7, 53.1] }]
        }
      },
      strategy: "Give deadlines a fixed place at the left, start each action with a verb, and put the owner directly beneath it."
    }
  ]
};
