const TelegramBot = require('node-telegram-bot-api');
const axios = require('axios');
const config = require('../config');
const { logger } = require('../middleware/logger');
// Note: Dependencies like `executor` and `db` will be invoked in the handler routing to avoid circular deps during init.

let bot;

if (config.TELEGRAM_MODE === 'webhook') {
  bot = new TelegramBot(config.TELEGRAM_BOT_TOKEN, { polling: false });
  const webhookUrl = `${config.ALLOWED_ORIGINS[0]}${config.TELEGRAM_WEBHOOK_PATH}`;
  bot.setWebHook(webhookUrl, { secret_token: config.TELEGRAM_WEBHOOK_SECRET })
    .then(() => logger.info({ event_type: 'telegram_init' }, 'Telegram Webhook set'))
    .catch(err => logger.error({ event_type: 'telegram_error', err }, 'Failed to set webhook'));
} else {
    bot = new TelegramBot(config.TELEGRAM_BOT_TOKEN, { polling: { interval: 300, timeout: 10 } });
  logger.info({ event_type: 'telegram_init' }, 'Telegram Polling started');
  // 🚨 FIX: Catch polling errors to prevent fatal crashes and allow auto-reconnection
  bot.on('polling_error', (error) => {
    logger.warn({ event_type: 'telegram_polling_error', message: error.message });
  });

  // [AUDIT-FIX-TELEGRAM-POLL 2026-06-26] Watchdog: if we see 5+ polling
  // errors within a 60-second window, the underlying long-poll is
  // wedged and node-telegram-bot-api does NOT always recover on its
  // own. Today (2026-06-29) the operator was unable to send /penny
  // commands for ~5h while the polling kept failing silently with
  // EFATAL: AggregateError. After the watchdog fires we tear down +
  // rebuild the bot, which forces a fresh long-poll connection.
  //
  // Why the threshold is 5 in 60s: each EFATAL AggregateError is
  // typically one dropped long-poll response. The library retries
  // automatically, but if 5+ drop within a minute it usually means
  // the underlying socket is stale (firewall idle timeout, ISP
  // reset, ngrok reconnect). 5/60s is conservative enough to avoid
  // thrashing on one-off blips and aggressive enough to recover
  // within 1-2 minutes of a sustained outage.
  let poll_err_count = 0;
  let poll_err_window_start = Date.now();
  bot.on('polling_error', (error) => {
    poll_err_count += 1;
    const now = Date.now();
    if (now - poll_err_window_start > 60_000) {
      poll_err_count = 1;
      poll_err_window_start = now;
    }
    if (poll_err_count >= 5) {
      logger.error({
        event_type: 'telegram_polling_restart',
        message: 'polling wedged (5+ errors in 60s) -- restarting bot',
        errors_in_window: poll_err_count,
      });
      poll_err_count = 0;
      poll_err_window_start = Date.now();
      restartPolling();
    }
  });

  // [TG-POLL-RESTART 2026-12-09] The watchdog used to call stopPolling()
  // and never start again, so after a network blip at boot (Dec 9, 05:49)
  // the bot stayed deaf to every command (/ps went unanswered) while
  // still sending. Now: stop, wait, start again. Errors are only logged;
  // if the network is still down the watchdog fires again and retries.
  let restarting = false;
  async function restartPolling() {
    if (restarting) return;
    restarting = true;
    try {
      // Plain stop (no cancel): it aborts the library's loop cleanly, so
      // startPolling below runs a single loop, never two.
      try { await bot.stopPolling(); } catch (_) { /* already stopped */ }
      await new Promise((r) => setTimeout(r, 5_000));
      await bot.startPolling();
      logger.info({ event_type: 'telegram_polling_resumed' }, 'Telegram polling restarted');
    } catch (err) {
      logger.error({ event_type: 'telegram_polling_restart_failed', err: err.message });
    } finally {
      restarting = false;
    }
  }

  // [TIER3-INTERACTIVE-COMMANDS 2026-06-25] Text-message handler.
  // Parses /penny <subcommand> [args] and forwards to the python-engine
  // command endpoint, then echoes the reply back to the chat.
  //
  // Only messages that pass isValidChat() are processed (same auth
  // model as the existing callback_query handler). Non-command
  // messages are silently ignored.
  //
  // Phase A+B+C (2026-06-25) extends this to also handle /nifty <cmd>
  // -- read-only Nifty queries. Per operator mandate, /nifty commands
  // NEVER mutate state; the gateway only ever sends GET to
  // python-engine /nifty/command/{cmd} (no POST endpoint exists
  // for /nifty by design).
  bot.on('message', async (msg) => {
    try {
      if (!isValidChat(msg.chat.id)) return;
      const text = (msg.text || '').trim();
      if (!text.startsWith('/')) return;

      // Route by prefix. /penny -> POST or GET. /nifty -> GET only.
      // Phase B (2026-06-25): /health and /regime (no prefix) go to
      // the top-level /command/{cmd} endpoint on python-engine.
      let prefix, cmd, args, url, mutateCommands, httpMethod;
      if (text.startsWith('/penny')) {
        prefix = '/penny';
        const rest = text.slice('/penny'.length).trim();
        const spaceIdx = rest.indexOf(' ');
        cmd = spaceIdx === -1 ? rest : rest.slice(0, spaceIdx);
        args = spaceIdx === -1 ? '' : rest.slice(spaceIdx + 1).trim();
        mutateCommands = new Set(['skip', 'unskip']);
        httpMethod = mutateCommands.has((cmd || '').toLowerCase()) ? 'POST' : 'GET';
      } else if (text.startsWith('/nifty')) {
        prefix = '/nifty';
        const rest = text.slice('/nifty'.length).trim();
        const spaceIdx = rest.indexOf(' ');
        cmd = spaceIdx === -1 ? rest : rest.slice(0, spaceIdx);
        args = spaceIdx === -1 ? '' : rest.slice(spaceIdx + 1).trim();
        // Nifty commands are always GET (read-only).
        httpMethod = 'GET';
      } else if (text === '/health' || text.startsWith('/health ')) {
        prefix = '';
        const rest = text.slice('/health'.length).trim();
        cmd = rest === '' ? 'health' : rest.split(' ')[0];
        args = rest.split(' ').slice(1).join(' ');
        httpMethod = 'GET';
      } else if (text === '/regime' || text.startsWith('/regime ')) {
        prefix = '';
        const rest = text.slice('/regime'.length).trim();
        cmd = rest === '' ? 'regime' : rest.split(' ')[0];
        args = rest.split(' ').slice(1).join(' ');
        httpMethod = 'GET';
      } else if (text === '/status' || text.startsWith('/status ')) {
        prefix = '';
        const rest = text.slice('/status'.length).trim();
        cmd = rest === '' ? 'status' : rest.split(' ')[0];
        args = rest.split(' ').slice(1).join(' ');
        httpMethod = 'GET';
      } else if (text === '/performance' || text.startsWith('/performance ')) {
        prefix = '';
        const rest = text.slice('/performance'.length).trim();
        cmd = rest === '' ? 'performance' : rest.split(' ')[0];
        args = rest.split(' ').slice(1).join(' ');
        httpMethod = 'GET';
      } else if (text === '/halt' || text.startsWith('/halt ')
                 || text === '/resume' || text.startsWith('/resume ')) {
        // [HALT 2026-08-05] Kill switch. A bare /halt or /resume with no
        // argument is READ-ONLY (GET, shows state); supplying an argument is
        // the mutating form (POST). That asymmetry is deliberate: the natural
        // fat-finger — typing /halt to see whether we are halted — must not
        // itself halt trading, and /resume with no argument must not silently
        // re-arm a system somebody stopped for a reason.
        prefix = '';
        const isHalt = text.startsWith('/halt');
        const word = isHalt ? '/halt' : '/resume';
        args = text.slice(word.length).trim();
        cmd = word.slice(1);
        httpMethod = args ? 'POST' : 'GET';
      } else if (/^\/ps(@\w+)?(\s|$)/i.test(text)) {
        // [PS01 2026-12-08] The partner's status, owner chat only
        // (isValidChat above). Read-only; any argument is ignored.
        prefix = '';
        cmd = 'ps';
        args = '';
        httpMethod = 'GET';
      } else if (text === '/divisions' || text === '/bankroll') {
        // [DIVISION-BREAKDOWN 2026-07-15] Per-division P&L attribution.
        prefix = '';
        cmd = text.slice(1);   // 'divisions' or 'bankroll'
        args = '';
        httpMethod = 'GET';
      } else {
        // Not a command we handle; ignore silently.
        return;
      }

      // Some commands (e.g. /nifty help) need an empty cmd. Default to
      // 'help' so a bare /nifty returns the help text.
      const cmdOrHelp = (cmd || 'help').trim();
      // For top-level commands, URL is /command/{cmd}. For prefixed
      // commands, it's /{prefix}/command/{cmd}.
      if (prefix === '') {
        url = `${config.PYTHON_ENGINE_URL}/command/${encodeURIComponent(cmdOrHelp)}`;
      } else {
        url = `${config.PYTHON_ENGINE_URL}/${prefix}/command/${encodeURIComponent(cmdOrHelp)}`;
      }

      let reply;
      try {
        if (httpMethod === 'POST') {
          const resp = await axios.post(url, { args }, { timeout: 10_000 });
          reply = resp.data && resp.data.reply ? resp.data.reply : '(no reply from python-engine)';
        } else {
          // [PS01] The partner's data is behind the engine's internal secret.
          const options = cmd === 'ps'
            ? { timeout: 10_000, headers: { 'X-Internal-Secret': config.INTERNAL_API_SECRET } }
            : { timeout: 10_000 };
          const resp = await axios.get(url, options);
          reply = resp.data && resp.data.reply ? resp.data.reply : '(no reply from python-engine)';
        }
      } catch (err) {
        logger.error({
          event_type: 'command_dispatch_failed',
          prefix, cmd, args, err: err.message,
        }, 'Failed to dispatch command');
        reply = `Error: python-engine unreachable (${err.message}). Try again in a minute.`;
      }

      // Reply to the user. Cap at 4000 chars (Telegram limit is 4096).
      if (reply.length > 4000) reply = reply.slice(0, 3997) + '...';
      await bot.sendMessage(msg.chat.id, reply);
    } catch (e) {
      logger.error({
        event_type: 'command_handler_error',
        err: e.message,
      }, 'Unexpected error in command handler');
    }
  });
}


/**
 * Validates chat ID to prevent processing unauthorized commands/callbacks.
 */
const isValidChat = (chatId) => String(chatId) === config.TELEGRAM_CHAT_ID;

const formatSignalMessage = (signal) => {
  const stopPct = (((signal.close - signal.stop_loss) / signal.close) * 100).toFixed(2);
  const t1Pct = (((signal.target_1 - signal.close) / signal.close) * 100).toFixed(2);
  const t2Pct = (((signal.target_2 - signal.close) / signal.close) * 100).toFixed(2);
  
  // MarkdownV2 requires escaping specific characters
  const escapeMD = (str) => String(str).replace(/[_*[\]()~`>#+\-=|{}.!]/g, '\\$&');

  const text = `
\`\`\`text
SIGNAL - ${signal.ticker.padEnd(12)} Score: ${signal.score}/100
Sector: ${signal.sector || 'N/A'} Regime: ${signal.market_regime || 'N/A'}

Entry     ₹${signal.close}
Stop      ₹${signal.stop_loss.toString().padEnd(8)} -${stopPct}%
Target 1  ₹${signal.target_1.toString().padEnd(8)} +${t1Pct}%   (1.5R)
Target 2  ₹${signal.target_2.toString().padEnd(8)} +${t2Pct}%   (3.0R)

Shares    ${signal.shares}
Capital   ₹${(signal.shares * signal.close).toFixed(2)}
At Risk   ₹${signal.capital_at_risk}
Net EV    ₹${signal.net_ev || 'N/A'}
Vol Ratio ${signal.volume_ratio || 'N/A'}x     RSI: ${signal.rsi_14 || 'N/A'}
\`\`\`
`.trim();
  return text;
};

const _buildSignalMessage = (signal) => {
  const text = formatSignalMessage(signal);

  // callback_data hard limit is 64 bytes.
  // Format: ACTION:shortId:unix_ts  (max ~26 bytes)
  // shortId = first 8 chars of UUID (lowercase hex) — distinct from ticker names (uppercase)
  // [ROADMAP-2.5 2026-07-12] ts is taken at BUILD time and the callback
  // handler rejects presses older than 5 min -- so each retry attempt
  // rebuilds the message for a fresh timestamp instead of shipping
  // buttons that have already burned part of their 5-min life.
  const ts = Math.floor(Date.now() / 1000);
  const shortId = signal.signal_id.substring(0, 8);
  const cbExecute = `EXEC:${shortId}:${ts}`;
  const cbReject  = `REJ:${shortId}:${ts}`;

  const options = {
    parse_mode: 'MarkdownV2',
    reply_markup: {
      inline_keyboard: [
        [{ text: 'Execute Market & Place GTT', callback_data: cbExecute }],
        [{ text: 'Reject Signal', callback_data: cbReject }]
      ]
    }
  };
  return { text, options };
};

// [ROADMAP-2.5 2026-07-12] Retry parity with sendAlert: the EXEC-button
// path was still one-shot, so a transient Telegram error silently dropped
// a tradeable signal (the class of failure the 2026-07-11 sendAlert fix
// closed for plain alerts). Same detached 5s/15s/45s backoff. A signal
// delivered on retry has telegram_msg_id = NULL in received_signals
// (the caller already returned) -- acceptable: button handling uses the
// callback query's own message_id, not the stored one.
const _retrySignalAlertInBackground = async (signal) => {
  for (let i = 0; i < ALERT_RETRY_DELAYS_MS.length; i++) {
    await new Promise((resolve) => {
      const timer = setTimeout(resolve, ALERT_RETRY_DELAYS_MS[i]);
      if (typeof timer.unref === 'function') timer.unref();
    });
    try {
      const { text, options } = _buildSignalMessage(signal); // fresh button ts
      const msg = await bot.sendMessage(config.TELEGRAM_CHAT_ID, text, options);
      logger.info(
        { event_type: 'telegram_signal_retry_ok', attempt: i + 2, ticker: signal.ticker, message_id: msg.message_id },
        'Signal alert delivered on retry'
      );
      return;
    } catch (err) {
      if (i === ALERT_RETRY_DELAYS_MS.length - 1) {
        logger.error(
          { event_type: 'telegram_send_error', err, ticker: signal.ticker, attempts: ALERT_RETRY_DELAYS_MS.length + 1 },
          'Failed to send signal alert after all retries'
        );
        // A dropped EXEC alert is a trade the operator was never offered.
        recordUndeliveredAlert(
          `[SIGNAL ${signal.ticker}] ${JSON.stringify(signal).slice(0, 800)}`, err
        );
      } else {
        logger.warn(
          { event_type: 'telegram_signal_retry_failed', attempt: i + 2, ticker: signal.ticker, message: err.message },
          'Signal alert retry failed; will retry again'
        );
      }
    }
  }
};

const sendSignalAlert = async (signal) => {
  try {
    const { text, options } = _buildSignalMessage(signal);
    const msg = await bot.sendMessage(config.TELEGRAM_CHAT_ID, text, options);
    return msg.message_id;
  } catch (err) {
    logger.warn(
      { event_type: 'telegram_signal_retry_scheduled', ticker: signal.ticker, message: err.message },
      'Failed to send signal alert; retrying in background'
    );
    // Fire-and-forget: never throws (loop catches internally).
    _retrySignalAlertInBackground(signal);
    return null;
  }
};

// [ALERT-RETRY 2026-07-11] sendAlert was one-shot: on 2026-07-10 two
// transient EFATAL AggregateError network failures permanently dropped
// the 11:09 SCHAEFFLER momentum summary AND the 15:45 penny zero-accept
// watchdog alarm. Callers (python-engine /api/internal/notify posts) use
// a 5s timeout, so retries must not block the response: the first
// attempt is inline, the rest run detached with exponential backoff.
// Trade-off: retried alerts can arrive out of order, and a send that
// errored after Telegram actually accepted it can duplicate -- both are
// acceptable for operator alerts; a dropped watchdog alarm is not.
const ALERT_RETRY_DELAYS_MS = [5_000, 15_000, 45_000];

// [ALERT-DEADLETTER 2026-07-31] Retries are not enough on their own.
// On 2026-07-28 a momentum EXEC alert exhausted all three retries at 14:19
// IST and was simply gone -- the only trace was one ERROR line in a container
// log that, thanks to gzip rotation, later became unreadable. The operator had
// no way to know an alert had been addressed to them at all.
//
// Telegram is exactly the channel that is broken when this fires, so the
// escalation cannot be another Telegram message. Append the undelivered text
// to a JSONL dead-letter on the shared /data volume: it survives a container
// restart, it is greppable, and /api/health reports the backlog so the
// watchdog can see a silent alert path instead of inferring one.
const fs = require('fs');
const path = require('path');
const DEAD_LETTER_PATH = process.env.ALERT_DEAD_LETTER_PATH
  || path.join('/data', 'undelivered_alerts.jsonl');

const recordUndeliveredAlert = (message, err) => {
  const row = {
    ts: new Date().toISOString(),
    message: String(message).slice(0, 2000),
    error: err && err.message ? err.message : String(err),
  };
  try {
    fs.appendFileSync(DEAD_LETTER_PATH, JSON.stringify(row) + '\n');
    logger.error(
      { event_type: 'telegram_alert_dead_lettered', path: DEAD_LETTER_PATH },
      'Alert undeliverable after all retries; written to the dead-letter file'
    );
  } catch (writeErr) {
    // Last resort: the log line IS the record.
    logger.error(
      { event_type: 'telegram_dead_letter_write_failed', err: writeErr.message, undelivered: row },
      'Alert undeliverable AND the dead-letter write failed'
    );
  }
};

const _openDeadLetters = () => {
  let lines;
  try {
    lines = fs.readFileSync(DEAD_LETTER_PATH, 'utf8').split('\n').filter(Boolean);
  } catch (_) {
    return [];   // no file = nothing undelivered
  }
  // [S9 R2] Lines acknowledged by the reviewed backlog reconciliation are
  // recorded (by SHA-256) in an append-only sibling ledger. They stay in the
  // dead-letter file as evidence but no longer count as an open backlog.
  // Acknowledgement never resends the alert.
  const acknowledged = new Set();
  try {
    for (const line of fs.readFileSync(`${DEAD_LETTER_PATH}.ack.jsonl`, 'utf8').split('\n').filter(Boolean)) {
      try { acknowledged.add(JSON.parse(line).fingerprint); } catch (_) { /* torn line */ }
    }
  } catch (_) { /* no acknowledgements yet */ }
  const crypto = require('crypto');
  return lines.filter((line) => !acknowledged.has(crypto.createHash('sha256').update(line).digest('hex')));
};

const undeliveredAlertCount = () => _openDeadLetters().length;

// [S23-H1 2026-10-23] Open dead letters split by age. Health degrades only on
// recent ones; older ones stay reported as backlog until the reviewed
// reconciliation acknowledges them. An unreadable timestamp counts as recent.
const undeliveredAlertSummary = ({ now = Date.now(), recentMs } = {}) => {
  const open = _openDeadLetters();
  let recent = 0;
  let oldest = null;
  for (const line of open) {
    let ts = NaN;
    try { ts = Date.parse(JSON.parse(line).ts); } catch (_) { /* torn line */ }
    if (!Number.isFinite(ts) || now - ts < recentMs) recent += 1;
    if (Number.isFinite(ts) && (oldest === null || ts < oldest)) oldest = ts;
  }
  return { open: open.length, recent, oldest_ts: oldest === null ? null : new Date(oldest).toISOString() };
};

const _retryAlertInBackground = async (message) => {
  for (let i = 0; i < ALERT_RETRY_DELAYS_MS.length; i++) {
    // unref: a pending retry must not hold the process open on shutdown
    // (the express server keeps it alive during normal operation).
    await new Promise((resolve) => {
      const timer = setTimeout(resolve, ALERT_RETRY_DELAYS_MS[i]);
      if (typeof timer.unref === 'function') timer.unref();
    });
    try {
      await bot.sendMessage(config.TELEGRAM_CHAT_ID, message);
      logger.info({ event_type: 'telegram_send_retry_ok', attempt: i + 2 }, 'Alert delivered on retry');
      return;
    } catch (err) {
      if (i === ALERT_RETRY_DELAYS_MS.length - 1) {
        logger.error(
          { event_type: 'telegram_send_error', err, attempts: ALERT_RETRY_DELAYS_MS.length + 1 },
          'Failed to send alert after all retries'
        );
        recordUndeliveredAlert(message, err);
      } else {
        logger.warn(
          { event_type: 'telegram_send_retry_failed', attempt: i + 2, message: err.message },
          'Alert retry failed; will retry again'
        );
      }
    }
  }
};

const sendAlert = async (message) => {
  try {
    await bot.sendMessage(config.TELEGRAM_CHAT_ID, message);
    return true;
  } catch (err) {
    logger.warn(
      { event_type: 'telegram_send_retry_scheduled', message: err.message },
      'Failed to send alert; retrying in background'
    );
    // Fire-and-forget: never throws (loop catches internally).
    _retryAlertInBackground(message);
    return false;
  }
};

// [EXPIRY-OUTBOX 2026-10-05] One attempt, no background retry and no
// dead-letter: for callers that keep their own durable outbox and retry
// until delivery is acknowledged. Retrying here as well would duplicate.
// Only the error code is logged (Telegram error text can carry the bot URL).
const sendAlertOnce = async (message) => {
  try {
    await bot.sendMessage(config.TELEGRAM_CHAT_ID, message);
    return true;
  } catch (err) {
    logger.warn({ event_type: 'telegram_send_once_failed', code: err && err.code }, 'Alert not delivered; caller retries');
    return false;
  }
};

// [OUTBOX-CLASSIFY 2026-10-08] Durable outboxes need to know WHY a send
// failed: Telegram answering 400 means this message is bad (too long,
// unparsable) and will never be accepted, while network errors, 429 and 5xx
// are transient and mean later messages would fail too. The outbox steps
// over the first kind and stops on the second.
const sendAlertOnceDetailed = async (message) => {
  try {
    await bot.sendMessage(config.TELEGRAM_CHAT_ID, message);
    return { delivered: true, rejected: false };
  } catch (err) {
    const status = err && err.response && (err.response.statusCode
      || (err.response.body && err.response.body.error_code));
    const rejected = err && err.code === 'ETELEGRAM' && status === 400;
    logger.warn({ event_type: 'telegram_send_once_failed', code: err && err.code, status, rejected },
      'Alert not delivered; caller retries');
    return { delivered: false, rejected, status: status || null };
  }
};

module.exports = {
  bot,
  sendAlertOnceDetailed,
  isValidChat,
  sendSignalAlert,
  sendAlert,
  sendAlertOnce,
  // [ALERT-DEADLETTER 2026-07-31] Surfaced on /api/health so a silent alert
  // path is observable rather than inferred.
  undeliveredAlertCount,
  undeliveredAlertSummary,
  DEAD_LETTER_PATH
};

