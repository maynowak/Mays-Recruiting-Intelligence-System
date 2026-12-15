import json
from unittest.mock import MagicMock, patch

from agents.health import publisher, writer


def test_writer_component_is_published_by_allowlisted_publisher():
    private = {}

    def put_object(*, Bucket, Key, Body, **kwargs):
        private[Key] = Body if isinstance(Body, bytes) else Body.encode()

    with patch.object(writer, 'bucket', 'private-health'), \
         patch.object(writer.s3, 'put_object', side_effect=put_object), \
         patch.object(publisher, 'PRIVATE_BUCKET', 'private-health'), \
         patch.object(publisher, 'PUBLIC_BUCKET', 'public-status'), \
         patch.object(publisher, 's3_private') as s3_private, \
         patch.object(publisher, 's3_public') as s3_public:
        s3_private.list_objects_v2.return_value = {
            'Contents': [{'Key': 'components/cloudwatch_alarm/alarm.json'}]
        }
        s3_private.get_object.side_effect = lambda **kwargs: {
            'Body': MagicMock(read=lambda: private[kwargs['Key']])
        }
        write = writer.lambda_handler({
            'detail': {'alarmName': 'alarm', 'state': {'value': 'OK'}}
        }, None)
        publish = publisher.lambda_handler({}, None)

    assert write['statusCode'] == 200
    assert publish['statusCode'] == 200
    assert json.loads(s3_public.put_object.call_args.kwargs['Body'])['overall'] == 'OK'
    assert 'cloudwatch_alarm' in publisher.ALLOWLIST
