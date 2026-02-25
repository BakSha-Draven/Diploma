// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract DroneRegistry {
    struct DroneData {
        string droneId;
        int256 x;
        int256 y;
        int256 z;
        uint256 battery;
        uint256 timestamp;
    }

    // All records ever stored
    DroneData[] public records;

    // Mapping from droneId hash to the index of its latest record in `records`
    mapping(bytes32 => uint256) private _latestIndex;
    // Track whether a drone has ever stored data
    mapping(bytes32 => bool) private _hasData;

    event DroneDataStored(
        string droneId,
        int256 x,
        int256 y,
        int256 z,
        uint256 battery,
        uint256 timestamp
    );

    function storeDroneData(
        string calldata droneId,
        int256 x,
        int256 y,
        int256 z,
        uint256 battery
    ) external {
        uint256 ts = block.timestamp;
        records.push(DroneData(droneId, x, y, z, battery, ts));

        bytes32 key = keccak256(abi.encodePacked(droneId));
        _latestIndex[key] = records.length - 1;
        _hasData[key] = true;

        emit DroneDataStored(droneId, x, y, z, battery, ts);
    }

    function getRecordCount() external view returns (uint256) {
        return records.length;
    }

    function getLatestDroneData(string calldata droneId)
        external
        view
        returns (
            string memory,
            int256,
            int256,
            int256,
            uint256,
            uint256
        )
    {
        bytes32 key = keccak256(abi.encodePacked(droneId));
        require(_hasData[key], "No data for this drone");

        DroneData storage d = records[_latestIndex[key]];
        return (d.droneId, d.x, d.y, d.z, d.battery, d.timestamp);
    }
}
