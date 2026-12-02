/** The Hearthfall valley layout. Pure data: the sim builds the grid from this. */
export const MAP = {
  cols: 32,
  rows: 26,
  /** Path waypoints from the Wilds edge to the city gate (inclusive, axis-aligned legs). */
  path: [
    [31, 5], [22, 5], [22, 13], [15, 13], [15, 20], [7, 20],
  ] as [number, number][],
  /** Rectangles [c0, r0, c1, r1] inclusive. */
  city: [0, 17, 6, 25] as [number, number, number, number],
  factory: [1, 1, 13, 11] as [number, number, number, number],
  wilds: [27, 0, 31, 12] as [number, number, number, number],
  ore: [[3, 2], [4, 2], [3, 3], [9, 3], [10, 3], [10, 4], [2, 8], [3, 8]] as [number, number][],
  forest: [[12, 1], [13, 1], [13, 2], [12, 2], [1, 10], [1, 11], [0, 9], [0, 10], [13, 10], [13, 11]] as [number, number][],
  depot: [6, 7] as [number, number],
  workshop: [8, 9] as [number, number],
  /** Plots: tiles within this distance of the path (outside city/factory) are build plots. */
  plotDistance: 2,
};
