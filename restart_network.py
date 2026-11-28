from restart import RestartVote

class RestartNetwork:
    def __init__(self, network):
        self.network = network
        self.restart_vote = RestartVote()
        self.waiting_for_response = False
        self.incoming_request = False
    def send_restart_request(self):
        self.waiting_for_response = True
        return self.network.send({"type": "restart_request"})
    def send_restart_response(self, accepted):
        return self.network.send({"type": "restart_response", "accepted": accepted})
    def clear_wait(self):
        self.waiting_for_response = False