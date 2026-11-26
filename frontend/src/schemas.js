// GENERATED; npm run schemas
export const schemas={
  "CredentialInput": {
    "properties": {
      "code": {
        "type": "string",
        "maxLength": 64,
        "minLength": 1,
        "pattern": "^\\S+$",
        "title": "Code"
      },
      "name": {
        "type": "string",
        "maxLength": 120,
        "minLength": 1,
        "title": "Name"
      },
      "valid_from": {
        "type": "string",
        "format": "date-time",
        "title": "Valid From"
      },
      "valid_until": {
        "type": "string",
        "format": "date-time",
        "title": "Valid Until"
      }
    },
    "type": "object",
    "required": [
      "code",
      "name",
      "valid_from",
      "valid_until"
    ],
    "title": "CredentialInput"
  },
  "EventInput": {
    "properties": {
      "code": {
        "type": "string",
        "maxLength": 64,
        "minLength": 1,
        "pattern": "^\\S+$",
        "title": "Code"
      },
      "direction": {
        "type": "string",
        "enum": [
          "in",
          "out"
        ],
        "title": "Direction"
      }
    },
    "type": "object",
    "required": [
      "code",
      "direction"
    ],
    "title": "EventInput"
  },
  "EventList": {
    "properties": {
      "items": {
        "items": {
          "$ref": "#/definitions/EventOutput"
        },
        "type": "array",
        "title": "Items"
      },
      "limit": {
        "type": "integer",
        "title": "Limit"
      },
      "offset": {
        "type": "integer",
        "title": "Offset"
      }
    },
    "type": "object",
    "required": [
      "items",
      "limit",
      "offset"
    ],
    "title": "EventList"
  },
  "EventOutput": {
    "properties": {
      "id": {
        "type": "string",
        "title": "Id"
      },
      "code": {
        "type": "string",
        "title": "Code"
      },
      "direction": {
        "type": "string",
        "enum": [
          "in",
          "out"
        ],
        "title": "Direction"
      },
      "allowed": {
        "type": "boolean",
        "title": "Allowed"
      },
      "reason": {
        "type": "string",
        "title": "Reason"
      },
      "occurred_at": {
        "type": "string",
        "format": "date-time",
        "title": "Occurred At"
      }
    },
    "type": "object",
    "required": [
      "id",
      "code",
      "direction",
      "allowed",
      "reason",
      "occurred_at"
    ],
    "title": "EventOutput"
  },
  "HTTPValidationError": {
    "properties": {
      "detail": {
        "items": {
          "$ref": "#/definitions/ValidationError"
        },
        "type": "array",
        "title": "Detail"
      }
    },
    "type": "object",
    "title": "HTTPValidationError"
  },
  "Login": {
    "properties": {
      "username": {
        "type": "string",
        "title": "Username"
      },
      "password": {
        "type": "string",
        "title": "Password"
      }
    },
    "type": "object",
    "required": [
      "username",
      "password"
    ],
    "title": "Login"
  },
  "Refresh": {
    "properties": {
      "refresh_token": {
        "type": "string",
        "title": "Refresh Token"
      }
    },
    "type": "object",
    "required": [
      "refresh_token"
    ],
    "title": "Refresh"
  },
  "ReportOutput": {
    "properties": {
      "date": {
        "type": "string",
        "title": "Date"
      },
      "entries": {
        "type": "integer",
        "title": "Entries"
      },
      "exits": {
        "type": "integer",
        "title": "Exits"
      },
      "denied": {
        "type": "integer",
        "title": "Denied"
      }
    },
    "type": "object",
    "required": [
      "date",
      "entries",
      "exits",
      "denied"
    ],
    "title": "ReportOutput"
  },
  "Tokens": {
    "properties": {
      "access_token": {
        "type": "string",
        "title": "Access Token"
      },
      "refresh_token": {
        "type": "string",
        "title": "Refresh Token"
      },
      "token_type": {
        "type": "string",
        "title": "Token Type"
      }
    },
    "type": "object",
    "required": [
      "access_token",
      "refresh_token",
      "token_type"
    ],
    "title": "Tokens"
  },
  "ValidationError": {
    "properties": {
      "loc": {
        "items": {
          "anyOf": [
            {
              "type": "string"
            },
            {
              "type": "integer"
            }
          ]
        },
        "type": "array",
        "title": "Location"
      },
      "msg": {
        "type": "string",
        "title": "Message"
      },
      "type": {
        "type": "string",
        "title": "Error Type"
      },
      "input": {
        "title": "Input"
      },
      "ctx": {
        "type": "object",
        "title": "Context"
      }
    },
    "type": "object",
    "required": [
      "loc",
      "msg",
      "type"
    ],
    "title": "ValidationError"
  },
  "Problem": {
    "type": "object",
    "properties": {
      "type": {
        "type": "string"
      },
      "title": {
        "type": "string"
      },
      "status": {
        "type": "integer"
      },
      "request_id": {
        "type": "string"
      }
    },
    "required": [
      "type",
      "title",
      "status",
      "request_id"
    ]
  },
  "CredentialOutput": {
    "type": "object",
    "required": [
      "code",
      "blocked"
    ],
    "properties": {
      "code": {
        "type": "string"
      },
      "blocked": {
        "type": "boolean"
      }
    }
  }
};
