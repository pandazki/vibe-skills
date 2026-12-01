window.reviewNotes = {
  title: "Agent Chat",
  featured: [
    {
      id: "deadlines",
      title: "Put the deadlines beside the decisions",
      before: {
        src: "review-media/deadlines-before.webp",
        width: 680,
        height: 330,
        alt: "Two bullets say Priya must approve the release notes by Thursday at 3 PM and Alex must confirm the rollout window by Friday at 10 AM.",
        caption: "Each bullet starts with the topic. You have to read to the end to find the deadline."
      },
      after: {
        src: "review-media/deadlines-after.webp",
        width: 732,
        height: 384,
        alt: "Thursday at 3 PM lines up with Approve release notes and Priya. Friday at 10 AM lines up with Confirm the rollout window and Alex.",
        caption: "Thursday and Friday share a column. Each time lines up with one action and its owner."
      },
      strategy: "Give deadlines a fixed place at the left, start each action with a verb, and put the owner directly beneath it."
    },
    {
      id: "handoff-edit",
      title: "Change a deadline in the handoff",
      before: {
        src: "review-media/handoff-edit-before.webp",
        width: 684,
        height: 530,
        alt: "The original reply gives Alex a 10 AM deadline. A later message from the user asks to move it to Friday at 2 PM.",
        caption: "The correction becomes another message. Friday at 10 AM is still in the original reply."
      },
      after: {
        src: "review-media/handoff-edit-after.webp",
        width: 716,
        height: 400,
        alt: "In the editable handoff table, the focused Due cell for Alex’s rollout decision reads Fri 2 PM.",
        caption: "Alex’s revised time occupies the Due cell beside his name and rollout decision."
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
        caption: "Opening the PDF citation adds the excerpt to the body of the message."
      },
      after: {
        src: "review-media/citation-after.webp",
        width: 744,
        height: 304,
        alt: "Beside QA has signed off, the Launch brief page 4 link opens a floating excerpt quoting both deadlines.",
        caption: "The page reference sits beside QA status and opens the same excerpt in a popover."
      },
      strategy: "Anchor the quote to its page reference so readers can verify the wording and return to the same spot."
    }
  ],
  more: [
    {
      id: "composer",
      title: "Keep the composer compact",
      before: {
        src: "review-media/composer-before.webp",
        width: 780,
        height: 432,
        alt: "A message draft, the Rollout checklist PDF card, and the Attach and Send buttons occupy three rows. Ready to send appears twice.",
        caption: "The queued PDF gets a card of its own. “Ready to send” appears on the card and below the composer."
      },
      after: {
        src: "review-media/composer-after.webp",
        width: 780,
        height: 226,
        alt: "A removable Rollout checklist PDF chip appears above one row containing the paperclip, the same message draft and the Send arrow.",
        caption: "The filename stays visible above a single row for attaching, typing and sending."
      },
      strategy: "Keep the attachment easy to identify and remove. A one-line draft leaves more of the conversation visible on a phone."
    },
    {
      id: "conversations",
      title: "Dim the chat while switching threads",
      before: {
        src: "review-media/conversations-before.webp",
        width: 780,
        height: 766,
        alt: "A white Recent conversations drawer covers part of the Friday handoff. Chat text remains visible at full contrast on the right.",
        caption: "The drawer casts a shadow, but the exposed strip of chat stays at full contrast."
      },
      after: {
        src: "review-media/conversations-after.webp",
        width: 780,
        height: 770,
        alt: "A dark Recent drawer shows Friday handoff selected, with the conversation dimmed behind it.",
        caption: "The selected thread stands out in the dark drawer. The chat behind it dims."
      },
      strategy: "Use the exposed chat as the tap target for dismissing the drawer. Closing it returns focus to the conversations button."
    }
  ]
};
