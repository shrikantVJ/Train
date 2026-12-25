/** "Madurai - Mumbai" and "Howrah-New Delhi" both read as one pair. */
export const tidyName = (s: string) => s.replace(/\s*-\s*(?=[A-Z])/g, '–').replace(/\s+/g, ' ');
