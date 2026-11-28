CSS = '''
    window {
        background-color: transparent;
    }
    box {
        border-radius: 12px;
        padding: 10px;
        transition: background-color 0.5s ease; /* Smooth color transition */
        background-color: #828282;
    }
    picture {
        border-radius: 6px;
    }
    .preview-box {
        background-color: transparent;
        border: none;
        box-shadow: none;
        padding: 0px;
        margin: 0px;
    }
    .disconnected {
        background-color: #828282;
    }
    .connected {
        background-color: #0d6b02;
    }
    .recording {
        background-color: #a1000b;
    }
    label {
        color: white;
        font-weight: bold;
        font-size: 24px;
        margin: auto;
    }
    levelbar trough,
    levelbar block {
        border: none;
        background-image: none;
        box-shadow: none;
        opacity: 1.0;
        min-width: 7px;
        min-height: 0px;
    }
    levelbar trough {
        padding: 0;
        margin: 1px;
    }
    levelbar block.empty {
        background-color: transparent;
    }
    levelbar block.filled {
        background-color: #2ec27e; /* OBS Green */
    }
    levelbar block.filled.low {
        background-color: #2ec27e; /* OBS Green */
    }
    levelbar block.filled.high {
        background-color: #f5c211; /* OBS Yellow */
    }
    levelbar block.filled.full {
        background-color: #e01b24; /* OBS Red */
    }
'''
