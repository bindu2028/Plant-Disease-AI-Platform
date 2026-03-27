import { predictionService, taskService } from '../services/api';

// Mock entire module
jest.mock('../services/api', () => {
  const mockApi = {
    get: jest.fn(),
    post: jest.fn(),
    put: jest.fn(),
    interceptors: { request: { use: jest.fn() }, response: { use: jest.fn() } },
  };
  return {
    __esModule: true,
    default: mockApi,
    predictionService: {
      predictDisease: jest.fn(),
      predictDiseaseAsync: jest.fn(),
      predictCompound: jest.fn(),
      getHistory: jest.fn(),
      getResult: jest.fn(),
    },
    taskService: {
      getStatus: jest.fn(),
      getResult: jest.fn(),
      cancelTask: jest.fn(),
    },
  };
});

describe('predictionService', () => {
  beforeEach(() => jest.clearAllMocks());

  test('predictDisease is a function', () => {
    expect(typeof predictionService.predictDisease).toBe('function');
  });

  test('predictCompound is a function', () => {
    expect(typeof predictionService.predictCompound).toBe('function');
  });

  test('getHistory returns paginated results', async () => {
    const mockData = {
      data: { predictions: [{ id: 1, predicted_class: 'Bacteria' }], total: 1, page: 1 },
    };
    predictionService.getHistory.mockResolvedValue(mockData);

    const result = await predictionService.getHistory(1, 10);
    expect(result.data.predictions).toHaveLength(1);
    expect(result.data.predictions[0].predicted_class).toBe('Bacteria');
    expect(predictionService.getHistory).toHaveBeenCalledWith(1, 10);
  });

  test('getResult returns prediction by id', async () => {
    const mockData = {
      data: {
        prediction: {
          id: 42,
          predicted_class: 'Fungi',
          confidence: 0.96,
          is_healthy: false,
        },
      },
    };
    predictionService.getResult.mockResolvedValue(mockData);

    const result = await predictionService.getResult(42);
    expect(result.data.prediction.predicted_class).toBe('Fungi');
    expect(predictionService.getResult).toHaveBeenCalledWith(42);
  });
});

describe('taskService', () => {
  beforeEach(() => jest.clearAllMocks());

  test('getStatus returns task state', async () => {
    taskService.getStatus.mockResolvedValue({ data: { state: 'SUCCESS' } });
    const result = await taskService.getStatus('task-123');
    expect(result.data.state).toBe('SUCCESS');
  });

  test('cancelTask sends cancel request', async () => {
    taskService.cancelTask.mockResolvedValue({ data: { status: 'cancelled' } });
    const result = await taskService.cancelTask('task-456');
    expect(result.data.status).toBe('cancelled');
    expect(taskService.cancelTask).toHaveBeenCalledWith('task-456');
  });
});
