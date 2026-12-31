import pytest
from mock import MagicMock


class TestExceptions:
    def test_can_call(self):
        from tdameritrade.exceptions import TDAAPIError

        TDAAPIError()

    def test_handle_error_response(self):
        from tdameritrade.exceptions import handle_error_response, InvalidAuthToken

        resp = MagicMock(status_code=401)

        with pytest.raises(InvalidAuthToken):
            handle_error_response(resp)

    @pytest.mark.parametrize(
        "status_code,error_name",
        [
            (502, "ServerError"),
            (503, "ServerError"),
            (504, "ServerError"),
            (418, "TDAAPIError"),
        ],
    )
    @pytest.mark.parametrize("json_body", [True, False])
    def test_handle_other_error_responses(self, status_code, error_name, json_body):
        from tdameritrade import exceptions

        content = b'{"error": "upstream failure"}' if json_body else b"upstream failure"
        resp = MagicMock(status_code=status_code, content=content)

        with pytest.raises(getattr(exceptions, error_name)) as exc:
            exceptions.handle_error_response(resp)
        if json_body:
            assert exc.value.code == status_code
            assert exc.value.message == "upstream failure"
        else:
            assert exc.value.message is resp
