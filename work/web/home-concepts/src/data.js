// Shared content for the five home page concepts.
// Facts (dates, venues, session titles, partners) come from ai-baithak.com as of 19 Dec 2026.
// The wording is new and meant to be replaced; in the Next.js app this would come from the CMS or a content file.

export const REGISTER_URL = 'https://ai-baithak.com/register';

export const NEXT = {
  n: 9,
  title: 'Session 9',
  topic: 'Topic announced soon',
  iso: '2026-12-26T14:00:00+05:00',
  day: 'Saturday',
  date: '26 December',
  short: '26 Dec',
  time: '2:00 PM',
  venue: 'WorkMore, The Pavilion',
  area: 'Shahra-e-Faisal, Karachi',
};

export const SESSIONS = [
  { n: '8', kind: 'Session 8', title: 'Beyond vibe coding', date: '13 Dec', venue: 'Colabs, DHA Phase 5' },
  { n: 'W', kind: 'Workshop', title: 'LinkedIn optimization', date: '29 Oct', venue: 'SZABIST' },
  { n: '7', kind: 'Session 7', title: 'Build your first AI agent', date: '4 Oct', venue: 'Colabs, DHA Phase 5' },
  { n: 'X', kind: 'Exhibition', title: 'Karachi Youth Summit', date: '29 Sep', venue: 'Expo Center Karachi' },
  { n: '6', kind: 'Session 6', title: 'Beyond ChatGPT', date: '3 Sep', venue: 'University of Karachi' },
  { n: '5', kind: 'Session 5', title: 'Build with Claude', date: '16 Aug', venue: 'Colabs, DHA Phase 5' },
  { n: '4', kind: 'Session 4', title: 'Beyond prompting: LOOP engineering', date: '26 Jul', venue: 'Islamic Learning Center' },
  { n: '3', kind: 'Session 3', title: 'How to communicate with intelligence', date: '5 Jul', venue: 'Skill Training Center, Nazimabad' },
  { n: '2', kind: 'Session 2', title: 'Build your first app with AI', date: '14 Jun', venue: 'Kitab Ghar' },
  { n: '1', kind: 'Session 1', title: 'Open discussion', date: '24 May', venue: 'Queeta Hotel' },
];

export const STEPS = [
  { k: 'Watch', t: 'Someone shows what they built', d: 'A member opens their laptop and walks the room through a real thing they made with AI.' },
  { k: 'Build', t: 'Then you build it too', d: 'Laptops open. You try it yourself, with people on both sides who will help when you get stuck.' },
  { k: 'Talk', t: 'The room talks back', d: 'Questions, disagreements and better ideas. Nobody assumes you already know the answer.' },
];

export const PROGRAMS = [
  { status: 'Running now', name: 'AI for Everyone', d: 'The main sessions. One topic, one afternoon, everyone building.' },
  { status: 'Starting soon', name: 'Founders Meetup', d: 'Pitch what you are making to a room that will be straight with you.' },
  { status: 'Coming soon', name: 'AI Walk', d: 'A baithak with no chairs. We walk and talk about AI.' },
];

export const AUDIENCE = [
  { name: 'Students', d: 'Working on a final-year project, or only starting out.' },
  { name: 'Developers', d: 'Picking up AI by using it, not by reading about it.' },
  { name: 'Professionals', d: 'Thinking about a move into AI from another field.' },
  { name: 'Founders', d: 'Building with AI and looking for honest feedback.' },
  { name: 'Anyone curious', d: 'No background needed. Come knowing nothing.' },
];

export const WAYS = [
  { name: 'Come to a session', d: 'The simplest way in. Register and show up.', cta: 'Register' },
  { name: 'Volunteer', d: 'Help at the door, in the room or with the photos.', cta: 'Offer to help' },
  { name: 'Speak', d: 'Show the room something you built or learned.', cta: 'Share your idea' },
  { name: 'Host or sponsor', d: 'A room for forty people and a projector is the whole ask.', cta: 'Open a door' },
];

export const PARTNERS = ['Colabs', 'Kitab Ghar', 'Skill Valley', 'ACS UoK', 'The Learning Circle', 'Al Khidmat Foundation', 'Karachi Youth Summit', 'Queeta Hotel'];

export const FACTS = [
  { v: '10', l: 'sessions since May 2026' },
  { v: '0', l: 'rupees to attend, ever' },
  { v: '13', l: 'volunteers who run it' },
];

// A note an attendee left on the wall after a session (quoted on the current site).
export const WALL_QUOTE = 'I used to think AI was only for CS students, but after attending your session I realised that AI is for everyone.';

export const PHOTOS = {
  group: 'img/group.jpg',
  room: 'img/room.jpg',
  help: 'img/help.jpg',
  hands: 'img/hands.jpg',
  wall: 'img/wall.jpg',
  laptop: 'img/laptop.jpg',
};
