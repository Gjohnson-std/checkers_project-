from restart import RestartVote
import time

class RestartNetwork:
    def __init__(self, network):
        self.network = network
        self.restart_vote = RestartVote()
        self.waiting_for_response = False
        self.incoming_request = False
# Timeout for restart request to allow for popup to close in case of errors
        self.request_timeout = 30
        self.request_started_at = None

    def send_restart_request(self):
        if not self.network.connected:
            return False
        sent = self.network.send({"type": "restart_request"})

        if sent:
            self.waiting_for_response = True
            self.request_started_at = time.monotonic()
        return sent
    def send_restart_response(self, accepted):
        return self.network.send({"type": "restart_response", "accepted": accepted})
    def clear_wait(self):
        self.waiting_for_response = False
        self.request_started_at = None
    def check_timeout(self):
        if not self.waiting_for_response:
            return False
        if time.monotonic() - self.request_started_at >= self.request_timeout:
            self.clear_wait()
            self.restart_vote.cancel()
            return True
        
        return False
    def get_remaining_time(self):
        if not self.waiting_for_response or self.request_started_at is None:
            return 0
        elapsed = time.monotonic() - self.request_started_at
        return max(0, int(self.request_timeout - elapsed + 0.999))
    