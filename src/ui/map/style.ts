import type { TrainType } from '../../core/contracts';
/** One colour per class of train. Exported so the legend and search results can match the map. */
export const TRAIN_STYLE: Record<TrainType, { label: string; color: string; coaches: number }> = {
  vandebharat: { label: 'Vande Bharat', color: '#F3F6FF', coaches: 16 }, rajdhani: { label: 'Rajdhani', color: '#FF5C52', coaches: 21 }, shatabdi: { label: 'Shatabdi', color: '#FFE08A', coaches: 18 },
  duronto: { label: 'Duronto', color: '#B9E14A', coaches: 20 }, tejas: { label: 'Tejas', color: '#FF8E4A', coaches: 18 }, garibrath: { label: 'Garib Rath', color: '#4ED9A0', coaches: 18 },
  superfast: { label: 'Superfast', color: '#5FA8FF', coaches: 22 }, express: { label: 'Mail and Express', color: '#57D2C6', coaches: 22 }, passenger: { label: 'Passenger', color: '#AEB9CB', coaches: 14 },
  suburban: { label: 'Suburban', color: '#BC9DFF', coaches: 12 }, special: { label: 'Special', color: '#E9C393', coaches: 20 },
};
export const ACCENT = '#FFB23E';
export const FONT = '"Inter Variable", Inter, "Inter Display", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
export const MAP_CREDITS = 'Relief and borders: Natural Earth. Land cover and city lights: NASA. Railways: DataMeet open timetable (2016), CC0. Borders as shown in India.';
/** Label anchors for states, placed by eye. */
export const STATES: [string, number, number, number][] = [
  ['Rajasthan', 73.6, 26.6, 0], ['Maharashtra', 76.0, 19.4, 0], ['Madhya Pradesh', 78.4, 23.6, 0], ['Uttar Pradesh', 80.7, 27.2, 0], ['Gujarat', 71.5, 22.7, 0], ['Karnataka', 75.9, 14.6, 0], ['Tamil Nadu', 78.4, 11.0, 0], ['Andhra Pradesh', 78.9, 15.4, 0],
  ['Telangana', 79.2, 17.8, 0], ['Odisha', 84.2, 20.4, 0], ['Bihar', 85.8, 25.8, 0], ['West Bengal', 87.7, 23.2, 1], ['Jharkhand', 85.3, 23.7, 1], ['Chhattisgarh', 82.0, 21.4, 1], ['Kerala', 76.4, 10.4, 1], ['Assam', 92.8, 26.3, 0], ['Punjab', 75.4, 30.9, 1],
  ['Haryana', 76.3, 29.2, 1], ['Himachal Pradesh', 77.3, 32.0, 1], ['Uttarakhand', 79.2, 30.1, 1], ['Jammu and Kashmir', 74.9, 33.9, 1], ['Ladakh', 77.6, 34.6, 0], ['Arunachal Pradesh', 94.6, 28.1, 1], ['Meghalaya', 91.3, 25.5, 1], ['Nagaland', 94.5, 26.1, 1], ['Manipur', 93.9, 24.7, 1], ['Mizoram', 92.8, 23.3, 1], ['Tripura', 91.7, 23.8, 1], ['Sikkim', 88.5, 27.6, 1], ['Goa', 74.05, 15.35, 1],
];
export const SEAS: [string, number, number][] = [['Arabian Sea', 67.2, 15.2], ['Bay of Bengal', 87.6, 14.6], ['Indian Ocean', 77.5, 5.0]];
