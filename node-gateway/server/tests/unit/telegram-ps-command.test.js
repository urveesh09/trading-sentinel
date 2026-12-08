/**
 * [PS01] /ps in the owner's Telegram chat: forwarded to the engine with the
 * internal secret, answered in the same chat, and ignored from any other chat.
 */
const mockSendMessage = jest.fn().mockResolvedValue({});
const mockHandlers = {};

jest.mock('node-telegram-bot-api', () => jest.fn().mockImplementation(() => ({
  sendMessage: mockSendMessage,
  on: (event, handler) => { mockHandlers[event] = handler; },
})));
jest.mock('axios', () => ({ get: jest.fn(), post: jest.fn() }));
jest.mock('../../middleware/logger', () => ({
  logger: { error: jest.fn(), warn: jest.fn(), info: jest.fn() },
}));

const previousMode = process.env.TELEGRAM_MODE;
process.env.TELEGRAM_MODE = 'polling';   // the command handler exists only when polling

const axios = require('axios');
const config = require('../../config');
require('../../services/telegram');

afterAll(() => { process.env.TELEGRAM_MODE = previousMode; });

beforeEach(() => {
  jest.clearAllMocks();
  axios.get.mockResolvedValue({ data: { reply: 'Partner status' } });
});

const say = (text, chatId = config.TELEGRAM_CHAT_ID) => mockHandlers.message({ chat: { id: chatId }, text });

test.each(['/ps', '/PS', '/Ps ', '/ps@sentinel_bot', '/ps now'])('%s asks the engine and replies', async (text) => {
  await say(text);

  expect(axios.get).toHaveBeenCalledTimes(1);
  expect(axios.get).toHaveBeenCalledWith(`${config.PYTHON_ENGINE_URL}/command/ps`, {
    timeout: 10_000,
    headers: { 'X-Internal-Secret': config.INTERNAL_API_SECRET },
  });
  expect(mockSendMessage).toHaveBeenCalledWith(config.TELEGRAM_CHAT_ID, 'Partner status');
  expect(axios.post).not.toHaveBeenCalled();
});

test('another chat gets nothing and the engine is not asked', async () => {
  await say('/ps', '11111111');

  expect(axios.get).not.toHaveBeenCalled();
  expect(mockSendMessage).not.toHaveBeenCalled();
});

test.each(['/psx', 'ps', '/p'])('%s is not the status command', async (text) => {
  await say(text);

  expect(axios.get).not.toHaveBeenCalled();
});

test('other commands carry no secret and keep their own routes', async () => {
  await say('/performance');

  expect(axios.get).toHaveBeenCalledWith(`${config.PYTHON_ENGINE_URL}/command/performance`, { timeout: 10_000 });
});
