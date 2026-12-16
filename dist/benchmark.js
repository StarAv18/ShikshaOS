const benchmark = {
  synthetic: true,
  train: 1200,
  test: 300,
  gapOnly: {
    weights: [0.158909],
    bias: -0.931644,
    auc: 0.64,
    brier: 0.235,
    calibration: [
      [0.334, 0.374],
      [0.465, 0.448],
      [0.583, 0.574],
      [0.695, 0.697],
    ],
  },
  model: {
    weights: [0.1718993, -0.2558774],
    bias: 0.6591797,
    auc: 0.703,
    brier: 0.22,
    calibration: [
      [0.258, 0.259],
      [0.434, 0.466],
      [0.572, 0.592],
      [0.744, 0.733],
    ],
  },
  returns: [148, 260, 287],
};
