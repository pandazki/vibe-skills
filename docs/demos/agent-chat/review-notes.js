window.reviewNotes = {
  title: "Agent Chat",
  featured: [
    {
      id: "composer",
      title: "Keep the filename, drop the repeated status",
      before: {
        src: "review-media/composer-before.webp",
        width: 780,
        height: 432,
        alt: "A message draft, the Rollout checklist PDF card, and the Attach and Send buttons occupy three rows. Ready to send appears twice.",
        caption: "The queued PDF gets a card of its own. “Ready to send” appears on the card and below the composer.",
        markup: {
          label: "One file, two status labels",
          strokes: [{ kind: "underline", from: [18.97, 49.28], to: [52.05, 49.28] }]
        }
      },
      after: {
        src: "review-media/composer-after.webp?v=relay2",
        width: 780,
        height: 226,
        alt: "The Rollout checklist.pdf chip sits above the draft. A paperclip starts the typing row and a dark Send arrow ends it.",
        caption: "The filename stays above the draft. The outline shows where you’re typing.",
        markup: {
          label: "One file, one chip",
          strokes: [{ kind: "underline", from: [15.9, 35.84], to: [43.97, 35.84] }]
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
        src: "review-media/handoff-edit-after.webp?v=relay2",
        width: 716,
        height: 408,
        alt: "A dark outline surrounds Fri 2 PM in Alex’s Due cell. Dashed lines mark the other editable fields.",
        caption: "The outline follows the active field. Alex’s revised time sits beside his name and rollout decision.",
        markup: {
          label: "Edit the due cell",
          strokes: [{ kind: "underline", from: [71.65, 77.7], to: [85.47, 77.7] }]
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
        src: "review-media/citation-after.webp?v=relay2",
        width: 732,
        height: 302,
        alt: "The Launch brief page 4 link sits beside QA has signed off. The excerpt highlights “QA sign-off: complete.”",
        caption: "Open page 4 beside the QA status. The highlighted words show where the brief confirms it.",
        markup: {
          label: "The source’s exact words",
          strokes: [{ kind: "underline", from: [7.24, 81.46], to: [46.17, 81.46] }]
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
        src: "review-media/thread-header-after.webp?v=relay2",
        width: 780,
        height: 108,
        alt: "The mobile chat header shows the conversations menu and Friday handoff on a single line.",
        caption: "Friday handoff names the thread in one line beside the conversations menu.",
        markup: {
          label: "Name the thread once",
          strokes: [{ kind: "underline", from: [14.62, 66.67], to: [38.85, 66.67] }]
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
        src: "review-media/deadlines-after.webp?v=relay2",
        width: 732,
        height: 386,
        alt: "Thursday at 3 PM lines up with Approve release notes and Priya. Friday at 10 AM lines up with Confirm the rollout window and Alex.",
        caption: "Read down the left column for the times. The decision and its owner share a row.",
        markup: {
          label: "Give time a column",
          strokes: [{ kind: "underline", from: [2.87, 50.52], to: [15.71, 50.52] }]
        }
      },
      strategy: "Give deadlines a fixed place at the left, start each action with a verb, and put the owner directly beneath it."
    }
  ]
};
